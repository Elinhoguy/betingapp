"""
Service de stockage S3-compatible
"""
import boto3
from botocore.exceptions import NoCredentialsError, ClientError
from typing import Optional, BinaryIO
from app.core.config import settings


class StorageService:
    """Service pour stocker et récupérer des fichiers depuis S3/R2"""
    
    def __init__(self):
        self.bucket_name = settings.S3_BUCKET_NAME
        
        # Configuration du client S3
        self.client = boto3.client(
            's3',
            endpoint_url=settings.S3_ENDPOINT_URL,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
            region_name=settings.S3_REGION
        )
    
    async def upload_file(self, file_key: str, file_content: bytes) -> bool:
        """
        Upload un fichier vers le storage
        
        Args:
            file_key: Clé/chemin du fichier dans le bucket
            file_content: Contenu binaire du fichier
        
        Returns:
            True si succès, False sinon
        """
        try:
            self.client.put_object(
                Bucket=self.bucket_name,
                Key=file_key,
                Body=file_content,
                ContentType='application/pdf'
            )
            return True
        except NoCredentialsError:
            raise Exception("AWS credentials not available")
        except ClientError as e:
            raise Exception(f"S3 error: {str(e)}")
    
    async def download_file(self, file_key: str) -> bytes:
        """
        Télécharge un fichier depuis le storage
        
        Args:
            file_key: Clé/chemin du fichier dans le bucket
        
        Returns:
            Contenu binaire du fichier
        """
        try:
            response = self.client.get_object(
                Bucket=self.bucket_name,
                Key=file_key
            )
            return response['Body'].read()
        except ClientError as e:
            if e.response['Error']['Code'] == '404':
                raise Exception("File not found")
            raise Exception(f"S3 error: {str(e)}")
    
    async def delete_file(self, file_key: str) -> bool:
        """
        Supprime un fichier du storage
        
        Args:
            file_key: Clé/chemin du fichier dans le bucket
        
        Returns:
            True si succès
        """
        try:
            self.client.delete_object(
                Bucket=self.bucket_name,
                Key=file_key
            )
            return True
        except ClientError as e:
            raise Exception(f"S3 error: {str(e)}")
    
    def get_presigned_url(self, file_key: str, expiration: int = 3600) -> str:
        """
        Génère une URL signée pour accéder à un fichier privé
        
        Args:
            file_key: Clé/chemin du fichier dans le bucket
            expiration: Durée de validité en secondes (défaut: 1h)
        
        Returns:
            URL signée
        """
        try:
            url = self.client.generate_presigned_url(
                'get_object',
                Params={
                    'Bucket': self.bucket_name,
                    'Key': file_key
                },
                ExpiresIn=expiration
            )
            return url
        except Exception as e:
            raise Exception(f"Failed to generate presigned URL: {str(e)}")
    
    async def list_files(self, prefix: str = "") -> list:
        """
        Liste les fichiers avec un préfixe donné
        
        Args:
            prefix: Préfixe pour filtrer les fichiers
        
        Returns:
            Liste des clés de fichiers
        """
        try:
            response = self.client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefix
            )
            
            if 'Contents' in response:
                return [obj['Key'] for obj in response['Contents']]
            return []
        except ClientError as e:
            raise Exception(f"S3 error: {str(e)}")


# Instance singleton
storage_service = StorageService()
