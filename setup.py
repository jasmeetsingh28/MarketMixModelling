#!/usr/bin/env python3
"""
Marketing Analytics Dashboard - Automated Setup Script

This script automates the complete installation and setup process including:
- System dependencies (PostgreSQL, Node.js)
- Python virtual environment and dependencies
- Frontend Node.js dependencies
- PostgreSQL database setup and data loading
- Server startup

Usage:
    python setup.py [--skip-system] [--skip-frontend] [--reset-db] [--dev]

Options:
    --skip-system    Skip system dependency installation
    --skip-frontend  Skip frontend setup
    --reset-db       Reset and recreate database
    --dev           Start in development mode with auto-reload
    --no-start      Don't start servers after setup
"""

import os
import sys
import subprocess
import platform
import argparse
import time
import signal
import getpass
from pathlib import Path

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class MarketingAnalyticsSetup:
    def __init__(self):
        self.project_root = Path(__file__).parent.absolute()
        self.backend_dir = self.project_root / "backend"
        self.frontend_dir = self.project_root / "frontend"
        self.system_os = platform.system().lower()
        self.processes = []
        
    def print_header(self, text):
        """Print a formatted header"""
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
        print(f"{Colors.HEADER}{Colors.BOLD}{text.center(60)}{Colors.ENDC}")
        print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")
        
    def print_step(self, text):
        """Print a setup step"""
        print(f"{Colors.OKBLUE}🔧 {text}{Colors.ENDC}")
        
    def print_success(self, text):
        """Print a success message"""
        print(f"{Colors.OKGREEN}✅ {text}{Colors.ENDC}")
        
    def print_warning(self, text):
        """Print a warning message"""
        print(f"{Colors.WARNING}⚠️  {text}{Colors.ENDC}")
        
    def print_error(self, text):
        """Print an error message"""
        print(f"{Colors.FAIL}❌ {text}{Colors.ENDC}")
        
    def run_command(self, command, cwd=None, check=True, capture_output=False):
        """Run a shell command with error handling"""
        try:
            if capture_output:
                result = subprocess.run(
                    command, 
                    shell=True, 
                    cwd=cwd, 
                    check=check,
                    capture_output=True,
                    text=True
                )
                return result.stdout.strip()
            else:
                subprocess.run(command, shell=True, cwd=cwd, check=check)
                return True
        except subprocess.CalledProcessError as e:
            if capture_output:
                self.print_error(f"Command failed: {command}")
                self.print_error(f"Error: {e.stderr}")
            return False
            
    def check_command_exists(self, command):
        """Check if a command exists in the system"""
        try:
            subprocess.run(f"which {command}", shell=True, check=True, 
                         capture_output=True)
            return True
        except subprocess.CalledProcessError:
            return False
            
    def install_system_dependencies(self):
        """Install system-level dependencies"""
        self.print_header("Installing System Dependencies")
        
        if self.system_os == "darwin":  # macOS
            self.install_macos_dependencies()
        elif self.system_os == "linux":
            self.install_linux_dependencies()
        else:
            self.print_warning(f"Unsupported OS: {self.system_os}")
            self.print_warning("Please install PostgreSQL and Node.js manually")
            
    def install_macos_dependencies(self):
        """Install dependencies on macOS"""
        self.print_step("Installing macOS dependencies...")
        
        # Check if Homebrew is installed
        if not self.check_command_exists("brew"):
            self.print_step("Installing Homebrew...")
            install_brew = '/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"'
            if not self.run_command(install_brew):
                self.print_error("Failed to install Homebrew")
                return False
                
        # Install PostgreSQL
        if not self.check_command_exists("psql"):
            self.print_step("Installing PostgreSQL...")
            if not self.run_command("brew install postgresql@15"):
                self.print_error("Failed to install PostgreSQL")
                return False
                
        # Start PostgreSQL service
        self.print_step("Starting PostgreSQL service...")
        self.run_command("brew services start postgresql@15", check=False)
        
        # Install Node.js if not present
        if not self.check_command_exists("node"):
            self.print_step("Installing Node.js...")
            if not self.run_command("brew install node"):
                self.print_error("Failed to install Node.js")
                return False
                
        # Add PostgreSQL to PATH
        pg_path = '/opt/homebrew/opt/postgresql@15/bin'
        current_path = os.environ.get('PATH', '')
        if pg_path not in current_path:
            os.environ['PATH'] = f"{pg_path}:{current_path}"
            
        self.print_success("macOS dependencies installed successfully")
        return True
        
    def install_linux_dependencies(self):
        """Install dependencies on Linux"""
        self.print_step("Installing Linux dependencies...")
        
        # Update package list
        self.print_step("Updating package list...")
        if not self.run_command("sudo apt update"):
            self.print_error("Failed to update package list")
            return False
            
        # Install PostgreSQL
        if not self.check_command_exists("psql"):
            self.print_step("Installing PostgreSQL...")
            if not self.run_command("sudo apt install -y postgresql postgresql-contrib"):
                self.print_error("Failed to install PostgreSQL")
                return False
                
        # Start and enable PostgreSQL
        self.print_step("Starting PostgreSQL service...")
        self.run_command("sudo systemctl start postgresql", check=False)
        self.run_command("sudo systemctl enable postgresql", check=False)
        
        # Install Node.js
        if not self.check_command_exists("node"):
            self.print_step("Installing Node.js...")
            if not self.run_command("curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -"):
                self.print_error("Failed to add Node.js repository")
                return False
            if not self.run_command("sudo apt install -y nodejs"):
                self.print_error("Failed to install Node.js")
                return False
                
        self.print_success("Linux dependencies installed successfully")
        return True
        
    def setup_python_environment(self):
        """Set up Python virtual environment and install dependencies"""
        self.print_header("Setting Up Python Environment")
        
        # Check Python version
        python_version = self.run_command("python3 --version", capture_output=True)
        if not python_version:
            self.print_error("Python 3 is not installed")
            return False
            
        self.print_step(f"Using {python_version}")
        
        # Create virtual environment
        venv_path = self.backend_dir / "venv"
        if not venv_path.exists():
            self.print_step("Creating Python virtual environment...")
            if not self.run_command(f"python3 -m venv {venv_path}", cwd=self.backend_dir):
                self.print_error("Failed to create virtual environment")
                return False
        else:
            self.print_step("Virtual environment already exists")
            
        # Install backend dependencies
        self.print_step("Installing Python dependencies...")
        pip_path = venv_path / "bin" / "pip"
        if self.system_os == "windows":
            pip_path = venv_path / "Scripts" / "pip.exe"
            
        install_cmd = f"{pip_path} install -r requirements.txt"
        if not self.run_command(install_cmd, cwd=self.backend_dir):
            self.print_error("Failed to install Python dependencies")
            return False
            
        self.print_success("Python environment set up successfully")
        return True
        
    def setup_frontend(self):
        """Set up frontend dependencies"""
        self.print_header("Setting Up Frontend")
        
        # Check Node.js version
        node_version = self.run_command("node --version", capture_output=True)
        npm_version = self.run_command("npm --version", capture_output=True)
        
        if not node_version or not npm_version:
            self.print_error("Node.js or npm is not installed")
            return False
            
        self.print_step(f"Using Node.js {node_version} with npm {npm_version}")
        
        # Install frontend dependencies
        self.print_step("Installing frontend dependencies...")
        if not self.run_command("npm install", cwd=self.frontend_dir):
            self.print_error("Failed to install frontend dependencies")
            return False
            
        self.print_success("Frontend dependencies installed successfully")
        return True
        
    def setup_database(self, reset=False):
        """Set up PostgreSQL database and load data"""
        self.print_header("Setting Up Database")
        
        # Wait for PostgreSQL to be ready
        self.print_step("Waiting for PostgreSQL to be ready...")
        max_attempts = 30
        for attempt in range(max_attempts):
            if self.check_postgresql_connection():
                break
            time.sleep(1)
            if attempt == max_attempts - 1:
                self.print_error("PostgreSQL is not responding")
                return False
                
        # Run database setup script
        self.print_step("Setting up database and loading data...")
        python_path = self.backend_dir / "venv" / "bin" / "python"
        if self.system_os == "windows":
            python_path = self.backend_dir / "venv" / "Scripts" / "python.exe"
            
        setup_script = self.backend_dir / "setup_db.py"
        
        # Add reset flag if requested
        setup_cmd = f"{python_path} {setup_script}"
        if reset:
            setup_cmd += " --reset"
            
        if not self.run_command(setup_cmd, cwd=self.backend_dir):
            self.print_error("Failed to set up database")
            return False
            
        self.print_success("Database set up successfully")
        return True
        
    def check_postgresql_connection(self):
        """Check if PostgreSQL is accessible"""
        try:
            import psycopg2
            conn = psycopg2.connect(
                host='localhost',
                database='postgres',
                user=getpass.getuser(),
                port=5432
            )
            conn.close()
            return True
        except:
            return False
            
    def start_servers(self, dev_mode=False):
        """Start backend and frontend servers"""
        self.print_header("Starting Servers")
        
        # Start backend server
        self.print_step("Starting backend server...")
        python_path = self.backend_dir / "venv" / "bin" / "python"
        if self.system_os == "windows":
            python_path = self.backend_dir / "venv" / "Scripts" / "python.exe"
            
        backend_cmd = f"{python_path} server.py"
        if dev_mode:
            backend_cmd += " --reload"
            
        backend_process = subprocess.Popen(
            backend_cmd,
            shell=True,
            cwd=self.backend_dir
        )
        self.processes.append(backend_process)
        
        # Wait for backend to start
        time.sleep(3)
        
        # Start frontend server
        self.print_step("Starting frontend server...")
        frontend_cmd = "npm run dev"
        frontend_process = subprocess.Popen(
            frontend_cmd,
            shell=True,
            cwd=self.frontend_dir
        )
        self.processes.append(frontend_process)
        
        # Wait for frontend to start
        time.sleep(5)
        
        self.print_success("Servers started successfully!")
        print(f"\n{Colors.OKGREEN}{Colors.BOLD}🎉 Setup Complete!{Colors.ENDC}")
        print(f"{Colors.OKCYAN}📊 Frontend Dashboard: http://localhost:3000{Colors.ENDC}")
        print(f"{Colors.OKCYAN}🔌 Backend API: http://localhost:5001{Colors.ENDC}")
        print(f"{Colors.OKCYAN}📚 API Documentation: http://localhost:5001/docs{Colors.ENDC}")
        print(f"\n{Colors.WARNING}Press Ctrl+C to stop all servers{Colors.ENDC}")
        
    def cleanup_processes(self):
        """Clean up running processes"""
        self.print_step("Stopping servers...")
        for process in self.processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except:
                process.kill()
        self.print_success("All servers stopped")
        
    def run_setup(self, args):
        """Run the complete setup process"""
        try:
            self.print_header("Marketing Analytics Dashboard Setup")
            print(f"{Colors.OKCYAN}🚀 Starting automated setup process...{Colors.ENDC}")
            print(f"{Colors.OKCYAN}📁 Project directory: {self.project_root}{Colors.ENDC}")
            
            # Install system dependencies
            if not args.skip_system:
                if not self.install_system_dependencies():
                    return False
                    
            # Set up Python environment
            if not self.setup_python_environment():
                return False
                
            # Set up frontend
            if not args.skip_frontend:
                if not self.setup_frontend():
                    return False
                    
            # Set up database
            if not self.setup_database(reset=args.reset_db):
                return False
                
            # Start servers
            if not args.no_start:
                self.start_servers(dev_mode=args.dev)
                
                # Keep the script running
                try:
                    while True:
                        time.sleep(1)
                except KeyboardInterrupt:
                    self.cleanup_processes()
            else:
                self.print_success("Setup completed without starting servers")
                print(f"\n{Colors.OKCYAN}To start servers manually:{Colors.ENDC}")
                print(f"{Colors.OKCYAN}  Backend: cd backend && ./venv/bin/python server.py{Colors.ENDC}")
                print(f"{Colors.OKCYAN}  Frontend: cd frontend && npm run dev{Colors.ENDC}")
                
            return True
            
        except KeyboardInterrupt:
            self.print_warning("Setup interrupted by user")
            self.cleanup_processes()
            return False
        except Exception as e:
            self.print_error(f"Setup failed with error: {str(e)}")
            self.cleanup_processes()
            return False

def main():
    parser = argparse.ArgumentParser(
        description="Marketing Analytics Dashboard - Automated Setup",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python setup.py                    # Full setup and start servers
  python setup.py --skip-system      # Skip system dependency installation
  python setup.py --reset-db         # Reset database during setup
  python setup.py --dev              # Start in development mode
  python setup.py --no-start         # Setup only, don't start servers
        """
    )
    
    parser.add_argument(
        "--skip-system",
        action="store_true",
        help="Skip system dependency installation"
    )
    
    parser.add_argument(
        "--skip-frontend",
        action="store_true",
        help="Skip frontend setup"
    )
    
    parser.add_argument(
        "--reset-db",
        action="store_true",
        help="Reset and recreate database"
    )
    
    parser.add_argument(
        "--dev",
        action="store_true",
        help="Start in development mode with auto-reload"
    )
    
    parser.add_argument(
        "--no-start",
        action="store_true",
        help="Don't start servers after setup"
    )
    
    args = parser.parse_args()
    
    # Run setup
    setup = MarketingAnalyticsSetup()
    success = setup.run_setup(args)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()