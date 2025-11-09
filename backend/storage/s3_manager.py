"""
S3 storage manager for uploading trend data to AWS S3
"""
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
from loguru import logger
from backend.config import settings, is_aws_configured

try:
    import boto3
    from botocore.exceptions import ClientError, NoCredentialsError
    BOTO3_AVAILABLE = True
except ImportError:
    BOTO3_AVAILABLE = False
    logger.warning("boto3 not available - S3 features disabled")


class S3Manager:
    """Manages uploads to AWS S3"""
    
    def __init__(self):
        self.enabled = is_aws_configured() and BOTO3_AVAILABLE
        self.bucket_name = settings.S3_BUCKET_NAME
        self.region = settings.AWS_REGION
        
        if self.enabled:
            try:
                self.s3_client = boto3.client(
                    's3',
                    region_name=self.region,
                    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
                )
                logger.info(f"S3Manager initialized - bucket: {self.bucket_name}, region: {self.region}")
                self._verify_bucket()
            except Exception as e:
                logger.error(f"Failed to initialize S3 client: {e}")
                self.enabled = False
        else:
            logger.info("S3Manager disabled - will store locally only")
            self.s3_client = None
    
    def _verify_bucket(self):
        """Verify that the S3 bucket exists and is accessible"""
        if not self.enabled:
            return
        
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            logger.info(f"S3 bucket '{self.bucket_name}' is accessible")
        except ClientError as e:
            error_code = e.response['Error']['Code']
            if error_code == '404':
                logger.error(f"S3 bucket '{self.bucket_name}' does not exist")
            elif error_code == '403':
                logger.error(f"Access denied to S3 bucket '{self.bucket_name}'")
            else:
                logger.error(f"Error accessing S3 bucket: {e}")
            self.enabled = False
        except NoCredentialsError:
            logger.error("AWS credentials not found")
            self.enabled = False
    
    def upload_trends(self, source: str, trends_data: List[Dict[str, Any]], date: Optional[str] = None) -> bool:
        """
        Upload trend data to S3
        
        Args:
            source: Data source name (e.g., 'google_trends', 'twitter')
            trends_data: List of trend dictionaries
            date: Date string (YYYY-MM-DD), defaults to today
        
        Returns:
            True if upload successful, False otherwise
        """
        if not self.enabled:
            logger.warning("S3 upload skipped - S3 not enabled")
            return False
        
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # S3 key: trends/YYYY-MM-DD/source.json
        s3_key = f"trends/{date}/{source}.json"
        
        # Prepare data with metadata
        data = {
            "source": source,
            "date": date,
            "collected_at": datetime.now().isoformat(),
            "count": len(trends_data),
            "trends": trends_data
        }
        
        try:
            # Convert to JSON string
            json_data = json.dumps(data, indent=2, ensure_ascii=False)
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=json_data.encode('utf-8'),
                ContentType='application/json',
                Metadata={
                    'source': source,
                    'date': date,
                    'count': str(len(trends_data))
                }
            )
            
            logger.info(f"Uploaded {len(trends_data)} trends from {source} to s3://{self.bucket_name}/{s3_key}")
            return True
        
        except ClientError as e:
            logger.error(f"Error uploading to S3: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error uploading to S3: {e}")
            return False
    
    def download_trends(self, source: str, date: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Download trend data from S3
        
        Args:
            source: Data source name
            date: Date string (YYYY-MM-DD), defaults to today
        
        Returns:
            Dictionary containing trend data or None if not found
        """
        if not self.enabled:
            return None
        
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        s3_key = f"trends/{date}/{source}.json"
        
        try:
            response = self.s3_client.get_object(
                Bucket=self.bucket_name,
                Key=s3_key
            )
            
            data = json.loads(response['Body'].read().decode('utf-8'))
            logger.info(f"Downloaded {data.get('count', 0)} trends from s3://{self.bucket_name}/{s3_key}")
            return data
        
        except ClientError as e:
            if e.response['Error']['Code'] == 'NoSuchKey':
                logger.warning(f"Trend data not found in S3: {s3_key}")
            else:
                logger.error(f"Error downloading from S3: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error downloading from S3: {e}")
            return None
    
    def list_dates(self) -> List[str]:
        """List all dates with trend data in S3"""
        if not self.enabled:
            return []
        
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix='trends/',
                Delimiter='/'
            )
            
            dates = []
            for prefix in response.get('CommonPrefixes', []):
                # Extract date from prefix like 'trends/2025-11-06/'
                date = prefix['Prefix'].split('/')[1]
                dates.append(date)
            
            return sorted(dates, reverse=True)
        
        except Exception as e:
            logger.error(f"Error listing dates from S3: {e}")
            return []
    
    def upload_file(self, local_path: Path, s3_key: str) -> bool:
        """
        Upload a local file to S3
        
        Args:
            local_path: Path to local file
            s3_key: S3 object key
        
        Returns:
            True if upload successful, False otherwise
        """
        if not self.enabled:
            return False
        
        try:
            with open(local_path, 'rb') as f:
                self.s3_client.put_object(
                    Bucket=self.bucket_name,
                    Key=s3_key,
                    Body=f
                )
            
            logger.info(f"Uploaded file {local_path} to s3://{self.bucket_name}/{s3_key}")
            return True
        
        except Exception as e:
            logger.error(f"Error uploading file to S3: {e}")
            return False
    
    def sync_local_to_s3(self, local_dir: Path, s3_prefix: str = "trends/") -> int:
        """
        Sync local trend data to S3
        
        Args:
            local_dir: Local directory to sync
            s3_prefix: S3 prefix for uploaded files
        
        Returns:
            Number of files uploaded
        """
        if not self.enabled:
            logger.warning("Cannot sync to S3 - S3 not enabled")
            return 0
        
        uploaded_count = 0
        
        for json_file in local_dir.rglob("*.json"):
            # Get relative path from local_dir
            rel_path = json_file.relative_to(local_dir)
            s3_key = f"{s3_prefix}{rel_path.as_posix()}"
            
            if self.upload_file(json_file, s3_key):
                uploaded_count += 1
        
        logger.info(f"Synced {uploaded_count} files to S3")
        return uploaded_count


# Global S3 manager instance
s3_manager = S3Manager()

