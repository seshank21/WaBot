"""
WhatsApp AI Bot SaaS - RAG Pipeline
Core module for Google Drive indexing and AI-powered query processing.
"""

import asyncio
import hashlib
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import Document
from pinecone import Pinecone

from app.core.config import settings
from app.services.gdrive.extractor import GoogleDriveExtractor
from app.services.llm.prompts import get_system_prompt

logger = logging.getLogger(__name__)


class RAGPipeline:
    """
    Retrieval-Augmented Generation pipeline for WhatsApp AI Bot.
    
    Handles:
    - Document ingestion from Google Drive
    - Text chunking with semantic overlap
    - Embedding generation and vector storage
    - Context-aware query processing with hybrid language support
    """
    
    def __init__(self, tenant_id: str):
        self.tenant_id = tenant_id
        self.embeddings = OpenAIEmbeddings(
            model=settings.EMBEDDING_MODEL,
            openai_api_key=settings.OPENAI_API_KEY
        )
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=0.7,
            openai_api_key=settings.OPENAI_API_KEY
        )
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""]
        )
        
        # Initialize Pinecone
        self.pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        self.index = self.pc.Index(settings.PINECONE_INDEX_NAME)
        
        # Vector store with tenant namespace isolation
        self.vector_store = PineconeVectorStore(
            index=self.index,
            embedding=self.embeddings,
            namespace=f"tenant_{tenant_id}"
        )
    
    # ═══════════════════════════════════════════════════════════════════════════
    # DOCUMENT INGESTION
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def index_document(
        self,
        file_id: str,
        file_name: str,
        content: str,
        mime_type: str
    ) -> Dict[str, Any]:
        """
        Process and index a document from Google Drive.
        
        Args:
            file_id: Google Drive file ID
            file_name: Original file name
            content: Extracted text content
            mime_type: MIME type of the source file
            
        Returns:
            Dict with indexing results (chunk_count, vector_ids)
        """
        try:
            # Generate content hash for deduplication
            content_hash = hashlib.md5(content.encode()).hexdigest()
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(content)
            logger.info(f"Split document '{file_name}' into {len(chunks)} chunks")
            
            # Create Document objects with rich metadata
            documents = []
            vector_ids = []
            
            for idx, chunk in enumerate(chunks):
                vector_id = f"{self.tenant_id}_{file_id}_{idx}"
                vector_ids.append(vector_id)
                
                doc = Document(
                    page_content=chunk,
                    metadata={
                        "tenant_id": self.tenant_id,
                        "file_id": file_id,
                        "file_name": file_name,
                        "mime_type": mime_type,
                        "chunk_index": idx,
                        "total_chunks": len(chunks),
                        "content_hash": content_hash,
                        "indexed_at": datetime.now(timezone.utc).isoformat()
                    }
                )
                documents.append(doc)
            
            # Upsert to Pinecone with tenant namespace
            await asyncio.to_thread(
                self.vector_store.add_documents,
                documents,
                ids=vector_ids
            )
            
            logger.info(f"Indexed {len(documents)} chunks for file '{file_name}'")
            
            return {
                "success": True,
                "chunk_count": len(chunks),
                "vector_ids": vector_ids
            }
            
        except Exception as e:
            logger.error(f"Error indexing document {file_name}: {str(e)}")
            raise
    
    async def delete_document(self, file_id: str) -> bool:
        """
        Remove all vectors for a specific document.
        
        Args:
            file_id: Google Drive file ID to remove
            
        Returns:
            True if successful
        """
        try:
            # Delete by metadata filter in tenant namespace
            self.index.delete(
                filter={"file_id": {"$eq": file_id}},
                namespace=f"tenant_{self.tenant_id}"
            )
            logger.info(f"Deleted vectors for file_id: {file_id}")
            return True
        except Exception as e:
            logger.error(f"Error deleting document {file_id}: {str(e)}")
            raise
    
    # ═══════════════════════════════════════════════════════════════════════════
    # QUERY PROCESSING (RAG)
    # ═══════════════════════════════════════════════════════════════════════════
    
    async def query(
        self,
        user_query: str,
        customer_name: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        top_k: int = 5
    ) -> Dict[str, Any]:
        """
        Process a user query using RAG with hybrid language support.
        
        Handles queries in mixed languages (e.g., Hindi + English "Hinglish")
        by using multilingual embeddings and instructing the LLM to respond
        in the same language mix as the user.
        
        Args:
            user_query: The user's WhatsApp message
            customer_name: Customer's name for personalization
            conversation_history: Recent messages for context
            top_k: Number of relevant chunks to retrieve
            
        Returns:
            Dict with generated response and source citations
        """
        try:
            # Step 1: Retrieve relevant context from vector store
            relevant_docs = await asyncio.to_thread(
                self.vector_store.similarity_search_with_score,
                user_query,
                k=top_k
            )
            
            # Format context from retrieved documents
            context_parts = []
            sources = []
            
            for doc, score in relevant_docs:
                if score >= settings.SIMILARITY_THRESHOLD:
                    context_parts.append(doc.page_content)
                    sources.append({
                        "file_name": doc.metadata.get("file_name", "Unknown"),
                        "chunk_index": doc.metadata.get("chunk_index", 0),
                        "relevance_score": float(score)
                    })
            
            context = "\n\n---\n\n".join(context_parts) if context_parts else ""
            
            # Step 2: Build conversation context
            history_text = ""
            if conversation_history:
                history_text = "\n".join([
                    f"{'Customer' if msg['role'] == 'user' else 'Assistant'}: {msg['content']}"
                    for msg in conversation_history[-5:]  # Last 5 messages
                ])
            
            # Step 3: Create prompt with system instructions
            system_prompt = get_system_prompt(
                customer_name=customer_name,
                has_context=bool(context)
            )
            
            # Build the full prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", system_prompt),
                ("human", """
KNOWLEDGE BASE CONTEXT:
{context}

RECENT CONVERSATION:
{history}

CUSTOMER MESSAGE:
{query}

Please provide a helpful, natural response. Match the language style of the customer.
""")
            ])
            
            # Step 4: Generate response
            chain = prompt | self.llm
            
            response = await asyncio.to_thread(
                chain.invoke,
                {
                    "context": context or "No specific information found in knowledge base.",
                    "history": history_text or "No previous conversation.",
                    "query": user_query
                }
            )
            
            response_text = response.content
            
            logger.info(f"Generated response for query: {user_query[:50]}...")
            
            return {
                "response": response_text,
                "sources": sources,
                "has_context": bool(context),
                "model_used": settings.LLM_MODEL
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            # Fallback response
            return {
                "response": "I apologize, but I'm having trouble processing your request right now. Please try again in a moment.",
                "sources": [],
                "has_context": False,
                "error": str(e)
            }


class DocumentIndexer:
    """
    Handles batch processing of documents from Google Drive.
    Manages the complete indexing workflow.
    """
    
    def __init__(self, tenant_id: str, gdrive_credentials: Dict[str, str]):
        self.tenant_id = tenant_id
        self.rag_pipeline = RAGPipeline(tenant_id)
        self.extractor = GoogleDriveExtractor(gdrive_credentials)
    
    async def process_folder(self, folder_id: str) -> Dict[str, Any]:
        """
        Process all documents in a Google Drive folder.
        
        Args:
            folder_id: Google Drive folder ID to process
            
        Returns:
            Summary of processing results
        """
        results = {
            "processed": 0,
            "failed": 0,
            "documents": []
        }
        
        try:
            # List files in folder
            files = await self.extractor.list_files(folder_id)
            
            for file_info in files:
                file_id = file_info["id"]
                file_name = file_info["name"]
                mime_type = file_info["mimeType"]
                
                try:
                    # Extract text content
                    content = await self.extractor.extract_text(file_id, mime_type)
                    
                    if content:
                        # Index the document
                        index_result = await self.rag_pipeline.index_document(
                            file_id=file_id,
                            file_name=file_name,
                            content=content,
                            mime_type=mime_type
                        )
                        
                        results["processed"] += 1
                        results["documents"].append({
                            "file_id": file_id,
                            "file_name": file_name,
                            "chunk_count": index_result["chunk_count"],
                            "status": "indexed"
                        })
                    else:
                        logger.warning(f"No content extracted from {file_name}")
                        results["failed"] += 1
                        results["documents"].append({
                            "file_id": file_id,
                            "file_name": file_name,
                            "status": "no_content"
                        })
                        
                except Exception as e:
                    logger.error(f"Failed to process {file_name}: {str(e)}")
                    results["failed"] += 1
                    results["documents"].append({
                        "file_id": file_id,
                        "file_name": file_name,
                        "status": "failed",
                        "error": str(e)
                    })
            
            return results
            
        except Exception as e:
            logger.error(f"Error processing folder {folder_id}: {str(e)}")
            raise
    
    async def process_single_file(
        self,
        file_id: str,
        file_name: str,
        mime_type: str
    ) -> Dict[str, Any]:
        """
        Process a single file (used for webhook-triggered updates).
        
        Args:
            file_id: Google Drive file ID
            file_name: File name
            mime_type: MIME type
            
        Returns:
            Processing result
        """
        try:
            # First, delete existing vectors for this file (re-indexing)
            await self.rag_pipeline.delete_document(file_id)
            
            # Extract content
            content = await self.extractor.extract_text(file_id, mime_type)
            
            if not content:
                return {
                    "success": False,
                    "error": "No content could be extracted"
                }
            
            # Index the document
            result = await self.rag_pipeline.index_document(
                file_id=file_id,
                file_name=file_name,
                content=content,
                mime_type=mime_type
            )
            
            return {
                "success": True,
                "chunk_count": result["chunk_count"]
            }
            
        except Exception as e:
            logger.error(f"Error processing file {file_name}: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
