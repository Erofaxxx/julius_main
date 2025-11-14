"""
Analysis service that orchestrates AI agent and code execution
"""
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
import uuid

from app.services.ai_agent import AIAgent
from app.services.code_executor import CodeExecutor
from app.services.csv_service import CSVService
from app.models.database import Chat, Message, CSVFile
from app.core.config import settings


class AnalysisService:
    """Service for orchestrating CSV analysis"""

    def __init__(self):
        self.ai_agent = AIAgent()
        self.code_executor = CodeExecutor()
        self.csv_service = CSVService()

    async def process_analysis_request(
        self,
        chat_id: int,
        user_message: str,
        db: Session,
        csv_file_ids: Optional[List[int]] = None
    ) -> Dict[str, Any]:
        """
        Process an analysis request from the user

        Args:
            chat_id: Chat session ID
            user_message: User's analysis request
            db: Database session
            csv_file_ids: Optional list of specific CSV file IDs to analyze

        Returns:
            Analysis results with code, visualizations, etc.
        """
        # Get chat and related data
        chat = db.query(Chat).filter(Chat.id == chat_id).first()
        if not chat:
            raise ValueError("Chat not found")

        # Get CSV files to analyze
        if csv_file_ids:
            csv_files = db.query(CSVFile).filter(
                CSVFile.id.in_(csv_file_ids),
                CSVFile.user_id == chat.user_id
            ).all()
        else:
            # Use the primary CSV file from the chat
            csv_files = [chat.csv_file]

        if not csv_files:
            raise ValueError("No CSV files found for analysis")

        # Get chat history
        chat_history = self._get_chat_history(chat_id, db)

        # Prepare CSV metadata for AI
        csv_metadata = self._prepare_csv_metadata(csv_files)

        # Generate session ID for this analysis
        session_id = str(uuid.uuid4())

        # Try to execute analysis with retries
        max_retries = settings.MAX_RETRIES
        retry_count = 0
        previous_error = None
        execution_result = None
        ai_response = None

        while retry_count <= max_retries:
            # Generate code using AI agent
            ai_response = await self.ai_agent.analyze_and_generate_code(
                user_query=user_message,
                csv_metadata=csv_metadata,
                chat_history=chat_history,
                previous_error=previous_error
            )

            # If no code was generated, return just the analysis
            if not ai_response.get('code'):
                execution_result = {
                    "success": True,
                    "output": ai_response.get('analysis', ''),
                    "error": None,
                    "execution_time": 0,
                    "visualizations": []
                }
                break

            # Execute the generated code
            csv_file_paths = [csv_file.file_path for csv_file in csv_files]
            execution_result = await self.code_executor.execute_code(
                code=ai_response['code'],
                csv_file_paths=csv_file_paths,
                session_id=session_id
            )

            if execution_result['success']:
                break

            # If failed, prepare for retry
            previous_error = execution_result.get('error', 'Unknown error')
            retry_count += 1

            if retry_count > max_retries:
                # Max retries reached
                break

        # Save user message
        user_msg = Message(
            chat_id=chat_id,
            role='user',
            content=user_message
        )
        db.add(user_msg)

        # Save assistant response
        assistant_msg = Message(
            chat_id=chat_id,
            role='assistant',
            content=ai_response.get('analysis', ''),
            code=ai_response.get('code'),
            execution_result={
                'success': execution_result['success'],
                'output': execution_result.get('output', ''),
                'execution_time': execution_result.get('execution_time', 0),
                'stdout': execution_result.get('stdout', ''),
                'stderr': execution_result.get('stderr', '')
            } if execution_result else None,
            visualizations=execution_result.get('visualizations', []) if execution_result else None,
            error=execution_result.get('error') if execution_result and not execution_result['success'] else None
        )
        db.add(assistant_msg)
        db.commit()
        db.refresh(assistant_msg)

        # Prepare response
        response = {
            'message_id': assistant_msg.id,
            'analysis': ai_response.get('analysis', ''),
            'code': ai_response.get('code'),
            'execution_result': execution_result,
            'visualizations': execution_result.get('visualizations', []) if execution_result else [],
            'error': execution_result.get('error') if execution_result and not execution_result['success'] else None,
            'retry_count': retry_count
        }

        return response

    def _get_chat_history(self, chat_id: int, db: Session) -> List[Dict[str, str]]:
        """Get chat history for context"""
        messages = db.query(Message).filter(
            Message.chat_id == chat_id
        ).order_by(Message.created_at.desc()).limit(
            settings.MAX_CHAT_HISTORY * 2  # Get last N pairs of messages
        ).all()

        # Reverse to get chronological order
        messages = list(reversed(messages))

        # Format for AI
        history = []
        for msg in messages:
            history.append({
                'role': msg.role,
                'content': msg.content
            })

        return history

    def _prepare_csv_metadata(self, csv_files: List[CSVFile]) -> List[Dict[str, Any]]:
        """Prepare CSV metadata for AI agent"""
        metadata_list = []

        for csv_file in csv_files:
            metadata = {
                'original_filename': csv_file.original_filename,
                'row_count': csv_file.row_count,
                'columns': csv_file.columns,
                'preview_data': csv_file.preview_data
            }
            metadata_list.append(metadata)

        return self.csv_service.get_csv_metadata_for_ai(metadata_list)

    async def get_chat_messages(
        self,
        chat_id: int,
        db: Session,
        limit: int = 50
    ) -> List[Message]:
        """Get messages for a chat"""
        messages = db.query(Message).filter(
            Message.chat_id == chat_id
        ).order_by(Message.created_at.asc()).limit(limit).all()

        return messages
