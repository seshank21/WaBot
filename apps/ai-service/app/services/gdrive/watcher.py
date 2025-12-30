"""
Google Drive Watcher - Monitors folder for file changes using webhooks.
"""

import asyncio
import logging
import uuid
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

from app.core.config import settings

logger = logging.getLogger(__name__)


class GoogleDriveWatcher:
    """
    Watches a Google Drive folder for changes using push notifications.
    When files are added/modified, triggers re-indexing via webhook.
    """
    
    def __init__(self, credentials_dict: Dict[str, str], tenant_id: str):
        """
        Initialize the watcher.
        
        Args:
            credentials_dict: OAuth2 credentials
            tenant_id: Tenant ID for webhook routing
        """
        self.tenant_id = tenant_id
        self.credentials = Credentials(
            token=credentials_dict["access_token"],
            refresh_token=credentials_dict.get("refresh_token"),
            token_uri="https://oauth2.googleapis.com/token",
            client_id=credentials_dict.get("client_id"),
            client_secret=credentials_dict.get("client_secret")
        )
        self.service = build("drive", "v3", credentials=self.credentials)
    
    async def start_watching(
        self,
        folder_id: str,
        webhook_url: str,
        expiration_hours: int = 24
    ) -> Dict[str, str]:
        """
        Start watching a folder for changes.
        
        Creates a push notification channel that will POST to webhook_url
        when files in the folder are modified.
        
        Args:
            folder_id: Google Drive folder ID to watch
            webhook_url: URL to receive change notifications
            expiration_hours: Hours until the watch expires (max 24 for Drive API)
            
        Returns:
            Channel info (channel_id, resource_id, expiration)
        """
        try:
            channel_id = str(uuid.uuid4())
            expiration = datetime.now(timezone.utc) + timedelta(hours=expiration_hours)
            expiration_ms = int(expiration.timestamp() * 1000)
            
            # Create watch channel
            request_body = {
                "id": channel_id,
                "type": "web_hook",
                "address": webhook_url,
                "expiration": expiration_ms,
                "payload": True,
                "token": self.tenant_id  # Used to route to correct tenant
            }
            
            # Watch the folder with changes.watch
            response = await asyncio.to_thread(
                lambda: self.service.files().watch(
                    fileId=folder_id,
                    body=request_body
                ).execute()
            )
            
            logger.info(f"Started watching folder {folder_id} for tenant {self.tenant_id}")
            
            return {
                "channel_id": response["id"],
                "resource_id": response["resourceId"],
                "expiration": response["expiration"]
            }
            
        except Exception as e:
            logger.error(f"Error starting folder watch: {str(e)}")
            raise
    
    async def stop_watching(self, channel_id: str, resource_id: str) -> bool:
        """
        Stop watching a folder.
        
        Args:
            channel_id: The watch channel ID
            resource_id: The resource ID from the watch response
            
        Returns:
            True if successfully stopped
        """
        try:
            await asyncio.to_thread(
                lambda: self.service.channels().stop(
                    body={
                        "id": channel_id,
                        "resourceId": resource_id
                    }
                ).execute()
            )
            
            logger.info(f"Stopped watching channel {channel_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error stopping folder watch: {str(e)}")
            return False
    
    async def get_changes(
        self,
        start_page_token: Optional[str] = None
    ) -> Dict:
        """
        Get list of changed files since last check.
        
        Used to poll for changes if webhooks aren't available,
        or to get details after receiving a webhook notification.
        
        Args:
            start_page_token: Token from previous changes request
            
        Returns:
            Dict with changes list and new page token
        """
        try:
            if not start_page_token:
                # Get initial page token
                response = await asyncio.to_thread(
                    lambda: self.service.changes().getStartPageToken().execute()
                )
                start_page_token = response["startPageToken"]
            
            # Get changes
            changes = []
            page_token = start_page_token
            
            while True:
                response = await asyncio.to_thread(
                    lambda: self.service.changes().list(
                        pageToken=page_token,
                        spaces="drive",
                        fields="nextPageToken, newStartPageToken, changes(fileId, file(id, name, mimeType, trashed, modifiedTime))"
                    ).execute()
                )
                
                for change in response.get("changes", []):
                    file_info = change.get("file")
                    if file_info and not file_info.get("trashed"):
                        changes.append({
                            "file_id": change["fileId"],
                            "name": file_info.get("name"),
                            "mime_type": file_info.get("mimeType"),
                            "modified_time": file_info.get("modifiedTime")
                        })
                
                if "nextPageToken" in response:
                    page_token = response["nextPageToken"]
                else:
                    break
            
            return {
                "changes": changes,
                "new_page_token": response.get("newStartPageToken", start_page_token)
            }
            
        except Exception as e:
            logger.error(f"Error getting changes: {str(e)}")
            raise


async def handle_gdrive_webhook(
    channel_id: str,
    resource_id: str,
    tenant_id: str,
    headers: Dict[str, str]
) -> Dict:
    """
    Handle incoming Google Drive webhook notification.
    
    This is called when Google sends a push notification about file changes.
    
    Args:
        channel_id: The watch channel ID
        resource_id: The resource that changed
        tenant_id: Tenant ID from channel token
        headers: Request headers with change details
        
    Returns:
        Processing result
    """
    # Extract change type from headers
    resource_state = headers.get("X-Goog-Resource-State", "")
    changed = headers.get("X-Goog-Changed", "")
    
    logger.info(f"Received Drive webhook: state={resource_state}, changed={changed}")
    
    if resource_state == "sync":
        # Initial sync notification, ignore
        return {"status": "sync_ack"}
    
    if resource_state == "change":
        # File was modified - trigger re-indexing
        # In production, this would queue a job to process the change
        return {
            "status": "change_detected",
            "tenant_id": tenant_id,
            "resource_id": resource_id,
            "action": "reindex_required"
        }
    
    return {"status": "unhandled", "state": resource_state}
