"""
CSV file processing service
"""
import os
import uuid
import pandas as pd
from typing import Dict, Any, List
from pathlib import Path
from datetime import datetime

from app.core.config import settings


class CSVService:
    """Service for processing CSV files"""

    def __init__(self):
        self.upload_dir = settings.UPLOAD_DIR
        os.makedirs(self.upload_dir, exist_ok=True)

    async def process_csv_file(
        self,
        file_content: bytes,
        original_filename: str,
        user_id: int
    ) -> Dict[str, Any]:
        """
        Process uploaded CSV file and extract metadata

        Args:
            file_content: Raw file content
            original_filename: Original filename
            user_id: User ID for organizing files

        Returns:
            Dictionary with file metadata
        """
        # Create user directory
        user_dir = os.path.join(self.upload_dir, str(user_id))
        os.makedirs(user_dir, exist_ok=True)

        # Generate unique filename
        file_extension = Path(original_filename).suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(user_dir, unique_filename)

        # Save file
        with open(file_path, 'wb') as f:
            f.write(file_content)

        # Extract metadata
        metadata = await self._extract_metadata(file_path, original_filename)
        metadata['file_path'] = file_path
        metadata['filename'] = unique_filename
        metadata['file_size'] = len(file_content)

        return metadata

    async def _extract_metadata(
        self,
        file_path: str,
        original_filename: str
    ) -> Dict[str, Any]:
        """Extract metadata from CSV file"""
        metadata = {
            'original_filename': original_filename,
            'columns': [],
            'row_count': 0,
            'preview_data': [],
            'error': None
        }

        try:
            # Try different encodings
            df = None
            for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
                try:
                    df = pd.read_csv(file_path, encoding=encoding)
                    break
                except UnicodeDecodeError:
                    continue

            if df is None:
                raise Exception("Could not decode file with any supported encoding")

            # Get row count
            metadata['row_count'] = len(df)

            # Get column information
            columns_info = []
            for col in df.columns:
                col_info = {
                    'name': str(col),
                    'dtype': str(df[col].dtype),
                    'non_null_count': int(df[col].count()),
                    'null_count': int(df[col].isnull().sum()),
                    'unique_count': int(df[col].nunique())
                }

                # Add sample values for categorical columns
                if df[col].dtype == 'object' and df[col].nunique() < 20:
                    col_info['unique_values'] = df[col].unique().tolist()[:10]

                # Add basic statistics for numeric columns
                if df[col].dtype in ['int64', 'float64']:
                    col_info['min'] = float(df[col].min()) if not df[col].isnull().all() else None
                    col_info['max'] = float(df[col].max()) if not df[col].isnull().all() else None
                    col_info['mean'] = float(df[col].mean()) if not df[col].isnull().all() else None

                columns_info.append(col_info)

            metadata['columns'] = columns_info

            # Get preview data (first 5 rows)
            preview_df = df.head(5)
            metadata['preview_data'] = preview_df.to_dict('records')

        except Exception as e:
            metadata['error'] = str(e)

        return metadata

    def get_csv_metadata_for_ai(
        self,
        csv_files_data: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Format CSV metadata for AI agent

        Args:
            csv_files_data: List of CSV file data from database

        Returns:
            Formatted metadata for AI
        """
        formatted_data = []

        for idx, csv_data in enumerate(csv_files_data):
            file_info = {
                'index': idx,
                'filename': csv_data.get('original_filename', 'unknown'),
                'row_count': csv_data.get('row_count', 0),
                'columns': []
            }

            # Format column information
            columns = csv_data.get('columns', [])
            for col in columns:
                col_info = {
                    'name': col.get('name'),
                    'type': col.get('dtype'),
                    'non_null': col.get('non_null_count'),
                    'unique': col.get('unique_count')
                }

                # Add additional info if available
                if 'unique_values' in col:
                    col_info['sample_values'] = col['unique_values'][:5]

                if 'min' in col and 'max' in col:
                    col_info['range'] = f"{col['min']} to {col['max']}"

                file_info['columns'].append(col_info)

            # Add preview data
            preview_data = csv_data.get('preview_data', [])
            if preview_data:
                file_info['preview'] = preview_data[:3]  # First 3 rows

            formatted_data.append(file_info)

        return formatted_data

    def delete_csv_file(self, file_path: str) -> bool:
        """Delete a CSV file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
