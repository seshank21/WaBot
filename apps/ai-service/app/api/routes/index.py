"""
Indexing API Routes - Handle document indexing from Google Drive
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any

from app.services.rag.pipeline import RAGPipeline, DocumentIndexer

router = APIRouter()


class IndexDocumentRequest(BaseModel):
    tenant_id: str
    file_id: str
    file_name: str
    content: str
    mime_type: str


class IndexFolderRequest(BaseModel):
    tenant_id: str
    folder_id: str
    gdrive_credentials: Dict[str, str]


class DeleteDocumentRequest(BaseModel):
    tenant_id: str
    file_id: str


@router.post("/index/document")
async def index_document(request: IndexDocumentRequest):
    """
    Index a single document (text already extracted).
    
    Used when content is pre-extracted or for testing.
    """
    try:
        pipeline = RAGPipeline(tenant_id=request.tenant_id)
        
        result = await pipeline.index_document(
            file_id=request.file_id,
            file_name=request.file_name,
            content=request.content,
            mime_type=request.mime_type
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index/folder")
async def index_folder(
    request: IndexFolderRequest,
    background_tasks: BackgroundTasks
):
    """
    Index all documents in a Google Drive folder.
    
    Runs in the background and returns immediately.
    """
    async def process_folder():
        indexer = DocumentIndexer(
            tenant_id=request.tenant_id,
            gdrive_credentials=request.gdrive_credentials
        )
        await indexer.process_folder(request.folder_id)
    
    background_tasks.add_task(process_folder)
    
    return {
        "status": "processing",
        "message": "Folder indexing started in background"
    }


@router.delete("/index/document")
async def delete_document(request: DeleteDocumentRequest):
    """
    Delete all vectors for a document.
    
    Called when a file is deleted from Google Drive.
    """
    try:
        pipeline = RAGPipeline(tenant_id=request.tenant_id)
        
        success = await pipeline.delete_document(file_id=request.file_id)
        
        return {"success": success}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
