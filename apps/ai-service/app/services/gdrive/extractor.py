"""
Google Drive Extractor - Text extraction from various document formats.
"""

import asyncio
import io
import logging
from typing import Dict, List, Optional

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
import PyPDF2
from docx import Document as DocxDocument

logger = logging.getLogger(__name__)

# Supported MIME types for extraction
SUPPORTED_MIME_TYPES = {
    "application/pdf": "pdf",
    "application/vnd.google-apps.document": "gdoc",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "docx",
    "application/vnd.google-apps.spreadsheet": "gsheet",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "xlsx",
    "text/plain": "txt",
    "text/csv": "csv",
}


class GoogleDriveExtractor:
    """
    Handles file listing and text extraction from Google Drive.
    Supports PDF, Google Docs, Word documents, and spreadsheets.
    """
    
    def __init__(self, credentials_dict: Dict[str, str]):
        """
        Initialize with OAuth credentials.
        
        Args:
            credentials_dict: Dict containing access_token, refresh_token, etc.
        """
        self.credentials = Credentials(
            token=credentials_dict["access_token"],
            refresh_token=credentials_dict.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=credentials_dict.get("client_id"),
            client_secret=credentials_dict.get("client_secret")
        )
        self.service = build("drive", "v3", credentials=self.credentials)
    
    async def list_files(
        self,
        folder_id: str,
        page_size: int = 100
    ) -> List[Dict[str, str]]:
        """
        List all supported files in a Google Drive folder.
        
        Args:
            folder_id: Google Drive folder ID
            page_size: Max files per request
            
        Returns:
            List of file info dicts (id, name, mimeType, modifiedTime)
        """
        try:
            # Build query for supported file types
            mime_queries = " or ".join([
                f"mimeType='{mime}'" for mime in SUPPORTED_MIME_TYPES.keys()
            ])
            query = f"'{folder_id}' in parents and ({mime_queries}) and trashed=false"
            
            files = []
            page_token = None
            
            while True:
                response = await asyncio.to_thread(
                    lambda: self.service.files().list(
                        q=query,
                        spaces="drive",
                        fields="nextPageToken, files(id, name, mimeType, modifiedTime, size)",
                        pageToken=page_token,
                        pageSize=page_size
                    ).execute()
                )
                
                files.extend(response.get("files", []))
                page_token = response.get("nextPageToken")
                
                if not page_token:
                    break
            
            logger.info(f"Found {len(files)} supported files in folder {folder_id}")
            return files
            
        except Exception as e:
            logger.error(f"Error listing files in folder {folder_id}: {str(e)}")
            raise
    
    async def extract_text(self, file_id: str, mime_type: str) -> Optional[str]:
        """
        Extract text content from a file.
        
        Args:
            file_id: Google Drive file ID
            mime_type: MIME type of the file
            
        Returns:
            Extracted text content or None
        """
        file_type = SUPPORTED_MIME_TYPES.get(mime_type)
        
        if not file_type:
            logger.warning(f"Unsupported MIME type: {mime_type}")
            return None
        
        try:
            if file_type == "gdoc":
                return await self._extract_google_doc(file_id)
            elif file_type == "gsheet":
                return await self._extract_google_sheet(file_id)
            elif file_type == "pdf":
                return await self._extract_pdf(file_id)
            elif file_type == "docx":
                return await self._extract_docx(file_id)
            elif file_type in ("txt", "csv"):
                return await self._extract_plain_text(file_id)
            elif file_type == "xlsx":
                return await self._extract_xlsx(file_id)
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error extracting text from file {file_id}: {str(e)}")
            raise
    
    async def _extract_google_doc(self, file_id: str) -> str:
        """Export Google Doc as plain text."""
        response = await asyncio.to_thread(
            lambda: self.service.files().export(
                fileId=file_id,
                mimeType="text/plain"
            ).execute()
        )
        return response.decode("utf-8") if isinstance(response, bytes) else response
    
    async def _extract_google_sheet(self, file_id: str) -> str:
        """Export Google Sheet as CSV."""
        response = await asyncio.to_thread(
            lambda: self.service.files().export(
                fileId=file_id,
                mimeType="text/csv"
            ).execute()
        )
        return response.decode("utf-8") if isinstance(response, bytes) else response
    
    async def _extract_pdf(self, file_id: str) -> str:
        """Download and extract text from PDF."""
        # Download file content
        request = self.service.files().get_media(fileId=file_id)
        file_buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(file_buffer, request)
        
        done = False
        while not done:
            _, done = await asyncio.to_thread(downloader.next_chunk)
        
        file_buffer.seek(0)
        
        # Extract text from PDF
        reader = PyPDF2.PdfReader(file_buffer)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        return "\n\n".join(text_parts)
    
    async def _extract_docx(self, file_id: str) -> str:
        """Download and extract text from Word document."""
        request = self.service.files().get_media(fileId=file_id)
        file_buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(file_buffer, request)
        
        done = False
        while not done:
            _, done = await asyncio.to_thread(downloader.next_chunk)
        
        file_buffer.seek(0)
        
        # Extract text from DOCX
        doc = DocxDocument(file_buffer)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        
        return "\n\n".join(paragraphs)
    
    async def _extract_plain_text(self, file_id: str) -> str:
        """Download plain text file."""
        request = self.service.files().get_media(fileId=file_id)
        file_buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(file_buffer, request)
        
        done = False
        while not done:
            _, done = await asyncio.to_thread(downloader.next_chunk)
        
        file_buffer.seek(0)
        return file_buffer.read().decode("utf-8")
    
    async def _extract_xlsx(self, file_id: str) -> str:
        """Download and extract text from Excel file."""
        import openpyxl
        
        request = self.service.files().get_media(fileId=file_id)
        file_buffer = io.BytesIO()
        downloader = MediaIoBaseDownload(file_buffer, request)
        
        done = False
        while not done:
            _, done = await asyncio.to_thread(downloader.next_chunk)
        
        file_buffer.seek(0)
        
        # Extract text from Excel
        workbook = openpyxl.load_workbook(file_buffer, read_only=True)
        text_parts = []
        
        for sheet in workbook.worksheets:
            sheet_text = f"Sheet: {sheet.title}\n"
            rows = []
            for row in sheet.iter_rows(values_only=True):
                row_text = ", ".join([str(cell) for cell in row if cell is not None])
                if row_text:
                    rows.append(row_text)
            sheet_text += "\n".join(rows)
            text_parts.append(sheet_text)
        
        return "\n\n".join(text_parts)
