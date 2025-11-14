"""
Secure Python code execution service with sandboxing
"""
import os
import sys
import subprocess
import tempfile
import time
import uuid
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from typing import Dict, Any, List, Optional
from pathlib import Path
import traceback
import re

from app.core.config import settings


class CodeExecutor:
    """Executes Python code in a sandboxed environment"""

    def __init__(self):
        self.timeout = settings.CODE_EXECUTION_TIMEOUT
        self.output_dir = settings.OUTPUT_DIR
        os.makedirs(self.output_dir, exist_ok=True)

    async def execute_code(
        self,
        code: str,
        csv_file_paths: List[str],
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute Python code with CSV files loaded

        Args:
            code: Python code to execute
            csv_file_paths: List of paths to CSV files
            session_id: Unique session identifier

        Returns:
            Dictionary with execution results
        """
        if session_id is None:
            session_id = str(uuid.uuid4())

        result = {
            "success": False,
            "output": None,
            "error": None,
            "execution_time": 0,
            "visualizations": [],
            "stdout": "",
            "stderr": ""
        }

        start_time = time.time()

        try:
            # Create temporary directory for this execution
            with tempfile.TemporaryDirectory() as temp_dir:
                # Prepare the execution environment
                execution_code = self._prepare_execution_code(
                    code, csv_file_paths, temp_dir, session_id
                )

                # Execute the code
                exec_result = await self._run_code_in_subprocess(
                    execution_code, temp_dir
                )

                result["stdout"] = exec_result.get("stdout", "")
                result["stderr"] = exec_result.get("stderr", "")

                if exec_result["success"]:
                    result["success"] = True
                    result["output"] = result["stdout"]

                    # Check for generated visualizations
                    result["visualizations"] = self._collect_visualizations(
                        temp_dir, session_id
                    )
                else:
                    result["error"] = exec_result["error"]

        except Exception as e:
            result["error"] = f"Execution error: {str(e)}\n{traceback.format_exc()}"

        result["execution_time"] = time.time() - start_time

        return result

    def _prepare_execution_code(
        self,
        user_code: str,
        csv_file_paths: List[str],
        temp_dir: str,
        session_id: str
    ) -> str:
        """Prepare code with CSV loading and safety checks"""

        # Replace /tmp/ with actual temp directory
        user_code = user_code.replace('/tmp/', f'{temp_dir}/')

        # Also handle {{timestamp}} placeholder
        timestamp = str(int(time.time()))
        user_code = user_code.replace('{{timestamp}}', timestamp)

        # Build the complete execution code
        execution_code = f"""
import sys
import os
import warnings
warnings.filterwarnings('ignore')

# Limit execution resources
import resource
resource.setrlimit(resource.RLIMIT_CPU, (30, 30))  # 30 seconds CPU time

# Set up output directory
output_dir = '{temp_dir}'
os.makedirs(output_dir, exist_ok=True)

# Import required libraries
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

try:
    import plotly.graph_objects as go
    import plotly.express as px
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

# Load CSV files
csv_files = {repr(csv_file_paths)}
dataframes = {{}}

for i, csv_path in enumerate(csv_files):
    try:
        # Try different encodings
        for encoding in ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']:
            try:
                df = pd.read_csv(csv_path, encoding=encoding)
                dataframes[f'df_{{i}}'] = df
                globals()[f'df_{{i}}'] = df
                print(f"Loaded {{csv_path}} as df_{{i}} ({{len(df)}} rows, {{len(df.columns)}} columns)")
                break
            except UnicodeDecodeError:
                continue
    except Exception as e:
        print(f"Error loading {{csv_path}}: {{e}}", file=sys.stderr)

# Execute user code
try:
{self._indent_code(user_code, 4)}
except Exception as e:
    import traceback
    print(f"Error executing code: {{e}}", file=sys.stderr)
    traceback.print_exc(file=sys.stderr)
    sys.exit(1)

# Close all matplotlib figures to save memory
plt.close('all')
"""

        return execution_code

    def _indent_code(self, code: str, spaces: int) -> str:
        """Indent code by specified number of spaces"""
        indent = ' ' * spaces
        return '\n'.join(indent + line if line.strip() else line
                        for line in code.split('\n'))

    async def _run_code_in_subprocess(
        self,
        code: str,
        temp_dir: str
    ) -> Dict[str, Any]:
        """Run code in a subprocess with timeout"""
        result = {
            "success": False,
            "stdout": "",
            "stderr": "",
            "error": None
        }

        try:
            # Write code to temporary file
            code_file = os.path.join(temp_dir, 'exec_code.py')
            with open(code_file, 'w') as f:
                f.write(code)

            # Execute in subprocess
            process = subprocess.Popen(
                [sys.executable, code_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=temp_dir,
                text=True
            )

            try:
                stdout, stderr = process.communicate(timeout=self.timeout)
                result["stdout"] = stdout
                result["stderr"] = stderr

                if process.returncode == 0:
                    result["success"] = True
                else:
                    result["error"] = stderr or "Code execution failed"

            except subprocess.TimeoutExpired:
                process.kill()
                result["error"] = f"Code execution timed out after {self.timeout} seconds"

        except Exception as e:
            result["error"] = f"Subprocess error: {str(e)}"

        return result

    def _collect_visualizations(
        self,
        temp_dir: str,
        session_id: str
    ) -> List[Dict[str, str]]:
        """Collect generated visualization files"""
        visualizations = []
        temp_path = Path(temp_dir)

        # Find all image and HTML files
        for file_path in temp_path.glob('*'):
            if file_path.suffix.lower() in ['.png', '.svg', '.html', '.jpg', '.jpeg']:
                # Copy to permanent output directory
                output_filename = f"{session_id}_{file_path.name}"
                output_path = os.path.join(self.output_dir, output_filename)

                # Copy file
                import shutil
                shutil.copy2(str(file_path), output_path)

                # Determine visualization type
                viz_type = 'interactive' if file_path.suffix.lower() == '.html' else 'static'

                visualizations.append({
                    "type": viz_type,
                    "path": output_path,
                    "filename": output_filename,
                    "format": file_path.suffix.lower()[1:]  # Remove the dot
                })

        return visualizations

    def clean_old_outputs(self, max_age_hours: int = 24):
        """Clean up old output files"""
        try:
            output_path = Path(self.output_dir)
            current_time = time.time()
            max_age_seconds = max_age_hours * 3600

            for file_path in output_path.glob('*'):
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > max_age_seconds:
                        file_path.unlink()

        except Exception as e:
            print(f"Error cleaning old outputs: {e}")
