#!/bin/bash

# PR Review Agent Startup Script
# This script helps you get the PR Review Agent running quickly

set -e

echo "🚀 PR Review Agent - Startup Script"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Docker is installed
check_docker() {
    if command -v docker &> /dev/null && command -v docker-compose &> /dev/null; then
        print_success "Docker and Docker Compose are installed"
        return 0
    else
        print_error "Docker or Docker Compose not found"
        echo "Please install Docker and Docker Compose first:"
        echo "https://docs.docker.com/get-docker/"
        return 1
    fi
}

# Check if .env file exists
check_env_file() {
    if [ -f .env ]; then
        print_success ".env file found"
        return 0
    else
        print_warning ".env file not found"
        if [ -f env.example ]; then
            print_status "Creating .env from env.example..."
            cp env.example .env
            print_warning "Please edit .env file with your tokens before continuing"
            return 1
        else
            print_error "No env.example file found"
            return 1
        fi
    fi
}

# Start services
start_services() {
    print_status "Starting PR Review Agent services..."
    
    # Pull latest images
    docker-compose pull
    
    # Build and start services
    docker-compose up -d --build
    
    print_status "Waiting for services to start..."
    sleep 10
    
    # Check if services are healthy
    if docker-compose ps | grep -q "Up"; then
        print_success "Services started successfully!"
        echo ""
        echo "🌐 Access URLs:"
        echo "   Frontend: http://localhost:3000"
        echo "   Backend API: http://localhost:8000"
        echo "   API Docs: http://localhost:8000/api/docs"
        echo ""
        return 0
    else
        print_error "Some services failed to start"
        echo "Check logs with: docker-compose logs"
        return 1
    fi
}

# Health check
health_check() {
    print_status "Performing health check..."
    
    # Check backend
    if curl -f http://localhost:8000/api/health &> /dev/null; then
        print_success "Backend is healthy"
    else
        print_warning "Backend health check failed"
    fi
    
    # Check frontend
    if curl -f http://localhost:3000 &> /dev/null; then
        print_success "Frontend is healthy"
    else
        print_warning "Frontend health check failed"
    fi
}

# Show logs
show_logs() {
    print_status "Showing recent logs..."
    docker-compose logs --tail=50
}

# Stop services
stop_services() {
    print_status "Stopping PR Review Agent services..."
    docker-compose down
    print_success "Services stopped"
}

# Show status
show_status() {
    print_status "Service status:"
    docker-compose ps
}

# Main menu
show_menu() {
    echo ""
    echo "Choose an option:"
    echo "1) Start services"
    echo "2) Stop services"
    echo "3) Restart services"
    echo "4) Show status"
    echo "5) Show logs"
    echo "6) Health check"
    echo "7) Setup development environment"
    echo "8) Clean up (remove containers and volumes)"
    echo "9) Exit"
    echo ""
}

# Setup development environment
setup_dev() {
    print_status "Setting up development environment..."
    
    # Install Python dependencies
    if command -v python3 &> /dev/null; then
        print_status "Installing Python dependencies..."
        pip3 install -r requirements.txt
        print_success "Python dependencies installed"
    else
        print_warning "Python 3 not found, skipping Python setup"
    fi
    
    # Install Node.js dependencies
    if command -v npm &> /dev/null; then
        print_status "Installing Node.js dependencies..."
        cd FRONTEND
        npm install
        cd ..
        print_success "Node.js dependencies installed"
    else
        print_warning "npm not found, skipping Node.js setup"
    fi
    
    print_success "Development environment setup complete!"
    echo ""
    echo "To run in development mode:"
    echo "Backend: python -m uvicorn api.main:app --reload --port 8000"
    echo "Frontend: cd FRONTEND && npm run dev"
}

# Clean up
cleanup() {
    print_status "Cleaning up containers and volumes..."
    docker-compose down -v --remove-orphans
    docker system prune -f
    print_success "Cleanup complete"
}

# Main script logic
main() {
    # Check prerequisites
    if ! check_docker; then
        exit 1
    fi
    
    # If no arguments, show interactive menu
    if [ $# -eq 0 ]; then
        while true; do
            show_menu
            read -p "Enter your choice [1-9]: " choice
            case $choice in
                1)
                    if check_env_file; then
                        start_services
                    else
                        print_error "Please configure .env file first"
                    fi
                    ;;
                2)
                    stop_services
                    ;;
                3)
                    stop_services
                    sleep 2
                    if check_env_file; then
                        start_services
                    fi
                    ;;
                4)
                    show_status
                    ;;
                5)
                    show_logs
                    ;;
                6)
                    health_check
                    ;;
                7)
                    setup_dev
                    ;;
                8)
                    cleanup
                    ;;
                9)
                    echo "Goodbye! 👋"
                    exit 0
                    ;;
                *)
                    print_error "Invalid option. Please choose 1-9."
                    ;;
            esac
            echo ""
            read -p "Press Enter to continue..."
        done
    fi
    
    # Handle command line arguments
    case "$1" in
        start)
            if check_env_file; then
                start_services
            fi
            ;;
        stop)
            stop_services
            ;;
        restart)
            stop_services
            sleep 2
            if check_env_file; then
                start_services
            fi
            ;;
        status)
            show_status
            ;;
        logs)
            show_logs
            ;;
        health)
            health_check
            ;;
        setup)
            setup_dev
            ;;
        clean)
            cleanup
            ;;
        *)
            echo "Usage: $0 {start|stop|restart|status|logs|health|setup|clean}"
            echo "Or run without arguments for interactive menu"
            exit 1
            ;;
    esac
}

# Run main function with all arguments
main "$@"
