"""
Query API Routes - Handle RAG queries from WhatsApp messages
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from app.services.rag.pipeline import RAGPipeline

router = APIRouter()


class QueryRequest(BaseModel):
    tenant_id: str
    query: str
    customer_name: Optional[str] = None
    customer_phone: str
    conversation_history: Optional[List[Dict[str, str]]] = None


class QueryResponse(BaseModel):
    response: str
    sources: List[Dict[str, Any]]
    has_context: bool
    model_used: str


@router.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a user query using RAG.
    
    This endpoint is called by the chat-server when a WhatsApp message arrives.
    It retrieves relevant context from the knowledge base and generates a response.
    """
    try:
        pipeline = RAGPipeline(tenant_id=request.tenant_id)
        
        result = await pipeline.query(
            user_query=request.query,
            customer_name=request.customer_name,
            conversation_history=request.conversation_history
        )
        
        return QueryResponse(
            response=result["response"],
            sources=result.get("sources", []),
            has_context=result.get("has_context", False),
            model_used=result.get("model_used", "unknown")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
