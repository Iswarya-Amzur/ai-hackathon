"""
Developer agent for code generation, architecture, and implementation.

This agent creates the technical implementation including code structure,
APIs, database schemas, and deployment configurations.
"""

import json
import logging
from typing import Any, Dict
from pathlib import Path

from langchain.schema import HumanMessage, SystemMessage

from .base import BaseAgent
from ..models.state import HackathonState, AgentResult, AgentStatus, CodeArtifacts
from ..config import Config
from ..tools import GitHubAdapter

logger = logging.getLogger(__name__)


class DeveloperAgent(BaseAgent):
    """
    Developer agent for technical implementation and code generation.
    
    Responsibilities:
    - Software architecture design
    - Code structure and scaffolding
    - API design and implementation
    - Database schema design
    - Deployment configuration
    - Testing strategy
    """
    
    def __init__(self, config: Config):
        """Initialize developer agent."""
        super().__init__(config, "developer")
        self.github_adapter = GitHubAdapter(config.github)
    
    async def execute(self, state: HackathonState) -> AgentResult:
        """
        Execute development tasks including architecture and code generation.
        
        Args:
            state: Current hackathon state
            
        Returns:
            AgentResult with code artifacts and implementation
        """
        try:
            project_name = state.project_name
            requirements = state.requirements
            design_specs = state.design_specs
            research_data = state.research_data
            
            # Create software architecture
            architecture = await self._design_architecture(project_name, requirements, research_data)
            
            # Generate API specifications
            api_specs = await self._design_api_specifications(project_name, architecture, requirements)
            
            # Design database schema
            database_schema = await self._design_database_schema(project_name, architecture, api_specs)
            
            # Generate code structure
            code_structure = await self._generate_code_structure(project_name, architecture)
            
            # Create implementation files
            implementation_files = await self._generate_implementation_files(
                project_name, architecture, api_specs, database_schema, design_specs
            )
            
            # Generate deployment configuration
            deployment_config = await self._create_deployment_configuration(project_name, architecture)
            
            # Create testing strategy
            testing_strategy = await self._create_testing_strategy(project_name, architecture, api_specs)
            
            # Save artifacts
            artifacts = []
            code_files = []
            
            # Save architecture document
            arch_doc = self._generate_architecture_document(architecture)
            arch_path = self._save_artifact(arch_doc, "architecture.md", state)
            artifacts.append(arch_path)
            
            # Save API documentation
            api_doc = self._generate_api_documentation(api_specs)
            api_path = self._save_artifact(api_doc, "api_documentation.md", state)
            artifacts.append(api_path)
            
            # Save database schema
            db_doc = self._generate_database_documentation(database_schema)
            db_path = self._save_artifact(db_doc, "database_schema.md", state)
            artifacts.append(db_path)
            
            # Save code files
            for file_path, content in implementation_files.items():
                full_path = self._save_artifact(content, file_path, state)
                artifacts.append(full_path)
                code_files.append(full_path)
            
            # Save deployment files
            for file_name, content in deployment_config.get('files', {}).items():
                deploy_path = self._save_artifact(content, file_name, state)
                artifacts.append(deploy_path)
            
            # Save testing documentation
            test_doc = self._generate_testing_documentation(testing_strategy)
            test_path = self._save_artifact(test_doc, "testing_strategy.md", state)
            artifacts.append(test_path)
            
            # Generate setup instructions
            setup_doc = self._generate_setup_instructions(architecture, deployment_config)
            setup_path = self._save_artifact(setup_doc, "setup_instructions.md", state)
            artifacts.append(setup_path)
            
            # Create GitHub repository if available
            repo_url = self._create_github_repository(project_name, implementation_files)
            
            # Create code artifacts object
            code_artifacts = CodeArtifacts(
                repository_url=repo_url,
                architecture_diagram=arch_path,
                api_documentation=api_path,
                deployment_instructions=setup_path,
                code_files=code_files
            )
            
            # Update state
            state.code_artifacts = code_artifacts
            
            return self.create_result(
                status=AgentStatus.COMPLETED,
                output={
                    "architecture": architecture,
                    "api_specs": api_specs,
                    "database_schema": database_schema,
                    "code_structure": code_structure,
                    "implementation_files": list(implementation_files.keys()),
                    "deployment_config": deployment_config,
                    "testing_strategy": testing_strategy,
                    "repository_url": repo_url
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Developer agent execution failed: {e}", exc_info=True)
            return self.create_result(
                status=AgentStatus.FAILED,
                errors=[str(e)]
            )
    
    async def _design_architecture(self, project_name: str, requirements, research_data) -> Dict[str, Any]:
        """Design software architecture based on requirements."""
        key_features = []
        if requirements and requirements.key_features:
            key_features = requirements.key_features
        
        tech_constraints = []
        if requirements and requirements.technical_constraints:
            tech_constraints = requirements.technical_constraints
        
        system_prompt = self._create_system_prompt(
            "You are a senior software architect designing a scalable, hackathon-appropriate system.",
            f"""
Project: {project_name}
Key Features: {key_features}
Technical Constraints: {tech_constraints}

Design a software architecture considering:
- Hackathon time constraints (24-48 hours)
- Rapid prototyping needs
- Scalability potential
- Modern best practices
- Technology stack selection

Respond with valid JSON in this format:
{{
    "architecture_pattern": "microservices/monolith/serverless",
    "technology_stack": {{
        "frontend": ["React", "Vue", "Angular"],
        "backend": ["Node.js", "Python Flask", "FastAPI"],
        "database": ["PostgreSQL", "MongoDB", "SQLite"],
        "infrastructure": ["Docker", "AWS", "Vercel"]
    }},
    "system_components": [
        {{
            "name": "API Gateway",
            "purpose": "route requests",
            "technology": "Express.js",
            "dependencies": ["auth service"]
        }}
    ],
    "data_flow": "description of how data flows through the system",
    "security_considerations": ["authentication", "authorization", "data validation"],
    "scalability_plan": "how the system can scale",
    "deployment_strategy": "containerized/serverless/traditional",
    "development_priorities": ["priority1", "priority2", "priority3"]
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Design architecture for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _design_api_specifications(self, project_name: str, architecture: Dict, requirements) -> Dict[str, Any]:
        """Design API specifications and endpoints."""
        components = architecture.get('system_components', [])
        tech_stack = architecture.get('technology_stack', {})
        
        system_prompt = self._create_system_prompt(
            "You are an API architect designing RESTful APIs with OpenAPI specifications.",
            f"""
Project: {project_name}
Backend Technology: {tech_stack.get('backend', [])}
System Components: {[c.get('name') for c in components]}

Design comprehensive API specifications including:
- RESTful endpoints
- Request/response schemas
- Authentication methods
- Error handling
- Rate limiting
- Documentation

Respond with valid JSON in this format:
{{
    "base_url": "/api/v1",
    "authentication": {{
        "type": "JWT/API_KEY/OAuth",
        "implementation": "description"
    }},
    "endpoints": [
        {{
            "path": "/users",
            "methods": ["GET", "POST"],
            "description": "User management",
            "request_schema": {{"field": "type"}},
            "response_schema": {{"field": "type"}},
            "authentication_required": true
        }}
    ],
    "error_handling": {{
        "error_codes": ["400", "401", "404", "500"],
        "error_format": {{"error": "message", "code": "ERROR_CODE"}}
    }},
    "rate_limiting": "requests per minute",
    "cors_policy": "origin configuration",
    "data_validation": "validation strategy"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Design API specifications for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _design_database_schema(self, project_name: str, architecture: Dict, api_specs: Dict) -> Dict[str, Any]:
        """Design database schema and data models."""
        database_tech = architecture.get('technology_stack', {}).get('database', [])
        endpoints = api_specs.get('endpoints', [])
        
        system_prompt = self._create_system_prompt(
            "You are a database architect designing efficient, normalized database schemas.",
            f"""
Project: {project_name}
Database Technology: {database_tech}
API Endpoints: {[e.get('path') for e in endpoints]}

Design database schema including:
- Entity relationship design
- Table structures
- Indexes for performance
- Data types and constraints
- Relationships and foreign keys
- Migration strategy

Respond with valid JSON in this format:
{{
    "database_type": "SQL/NoSQL",
    "tables": [
        {{
            "name": "users",
            "columns": [
                {{"name": "id", "type": "UUID", "constraints": ["PRIMARY KEY"]}},
                {{"name": "email", "type": "VARCHAR(255)", "constraints": ["UNIQUE", "NOT NULL"]}}
            ],
            "indexes": ["email", "created_at"],
            "relationships": [
                {{"table": "profiles", "type": "one_to_one", "foreign_key": "user_id"}}
            ]
        }}
    ],
    "data_relationships": "description of key relationships",
    "performance_considerations": ["consideration1", "consideration2"],
    "migration_strategy": "how to handle schema changes",
    "seed_data": "initial data requirements"
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Design database schema for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _generate_code_structure(self, project_name: str, architecture: Dict) -> Dict[str, Any]:
        """Generate code structure and project organization."""
        tech_stack = architecture.get('technology_stack', {})
        pattern = architecture.get('architecture_pattern', 'monolith')
        
        system_prompt = self._create_system_prompt(
            "You are a senior developer creating project structure and code organization.",
            f"""
Project: {project_name}
Architecture Pattern: {pattern}
Technology Stack: {tech_stack}

Create a comprehensive project structure including:
- Directory organization
- Configuration files
- Environment setup
- Build tools
- Development workflow

Respond with valid JSON in this format:
{{
    "project_structure": {{
        "frontend": {{
            "framework": "React/Vue/Angular",
            "directories": ["src/components", "src/pages", "src/utils"],
            "config_files": ["package.json", "vite.config.js"],
            "entry_point": "src/main.js"
        }},
        "backend": {{
            "framework": "Express/FastAPI/Django",
            "directories": ["src/routes", "src/models", "src/middleware"],
            "config_files": ["package.json", "requirements.txt"],
            "entry_point": "src/app.js"
        }},
        "shared": {{
            "directories": ["docs", "tests", "docker"],
            "config_files": ["README.md", "docker-compose.yml"]
        }}
    }},
    "development_setup": {{
        "prerequisites": ["Node.js", "Python", "Docker"],
        "installation_steps": ["step1", "step2"],
        "development_commands": {{"start": "npm run dev", "test": "npm test"}}
    }},
    "build_process": {{
        "frontend": "build command",
        "backend": "build command",
        "deployment": "deployment command"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Generate code structure for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    async def _generate_implementation_files(
        self, 
        project_name: str, 
        architecture: Dict, 
        api_specs: Dict, 
        database_schema: Dict,
        design_specs
    ) -> Dict[str, str]:
        """Generate actual implementation files."""
        tech_stack = architecture.get('technology_stack', {})
        
        files = {}
        
        # Generate package.json for Node.js projects
        if 'Node.js' in str(tech_stack.get('backend', [])) or 'React' in str(tech_stack.get('frontend', [])):
            files['package.json'] = self._generate_package_json(project_name, tech_stack)
        
        # Generate Python requirements.txt
        if 'Python' in str(tech_stack.get('backend', [])) or 'FastAPI' in str(tech_stack.get('backend', [])):
            files['requirements.txt'] = self._generate_requirements_txt(tech_stack)
        
        # Generate main application files
        backend_framework = self._get_primary_backend_framework(tech_stack)
        if backend_framework:
            files.update(self._generate_backend_files(backend_framework, api_specs, database_schema))
        
        frontend_framework = self._get_primary_frontend_framework(tech_stack)
        if frontend_framework:
            files.update(self._generate_frontend_files(frontend_framework, design_specs))
        
        # Generate Docker files
        files['Dockerfile'] = self._generate_dockerfile(tech_stack)
        files['docker-compose.yml'] = self._generate_docker_compose(project_name, tech_stack)
        
        # Generate environment configuration
        files['.env.example'] = self._generate_env_example(tech_stack, database_schema)
        
        # Generate README
        files['README.md'] = self._generate_readme(project_name, architecture, tech_stack)
        
        return files
    
    def _generate_package_json(self, project_name: str, tech_stack: Dict) -> str:
        """Generate package.json file."""
        package_name = project_name.lower().replace(' ', '-')
        
        package_json = {
            "name": package_name,
            "version": "1.0.0",
            "description": f"Hackathon project: {project_name}",
            "main": "src/app.js",
            "scripts": {
                "start": "node src/app.js",
                "dev": "nodemon src/app.js",
                "test": "jest",
                "build": "webpack --mode production"
            },
            "dependencies": {
                "express": "^4.18.0",
                "cors": "^2.8.5",
                "dotenv": "^16.0.0"
            },
            "devDependencies": {
                "nodemon": "^3.0.0",
                "jest": "^29.0.0"
            }
        }
        
        # Add frontend dependencies
        if 'React' in str(tech_stack.get('frontend', [])):
            package_json['dependencies'].update({
                "react": "^18.2.0",
                "react-dom": "^18.2.0",
                "@vitejs/plugin-react": "^4.0.0",
                "vite": "^4.4.0"
            })
        
        return json.dumps(package_json, indent=2)
    
    def _generate_requirements_txt(self, tech_stack: Dict) -> str:
        """Generate Python requirements.txt file."""
        requirements = [
            "fastapi==0.104.1",
            "uvicorn==0.24.0",
            "python-dotenv==1.0.0",
            "pydantic==2.5.0"
        ]
        
        # Add database drivers
        if 'PostgreSQL' in str(tech_stack.get('database', [])):
            requirements.append("psycopg2-binary==2.9.7")
        if 'MongoDB' in str(tech_stack.get('database', [])):
            requirements.append("pymongo==4.6.0")
        if 'SQLite' in str(tech_stack.get('database', [])):
            requirements.append("sqlite3")
        
        return '\n'.join(requirements)
    
    def _generate_backend_files(self, framework: str, api_specs: Dict, database_schema: Dict) -> Dict[str, str]:
        """Generate backend implementation files."""
        files = {}
        
        if framework.lower() in ['express', 'node.js']:
            files.update(self._generate_express_files(api_specs, database_schema))
        elif framework.lower() in ['fastapi', 'python']:
            files.update(self._generate_fastapi_files(api_specs, database_schema))
        
        return files
    
    def _generate_express_files(self, api_specs: Dict, database_schema: Dict) -> Dict[str, str]:
        """Generate Express.js backend files."""
        files = {}
        
        # Main app file
        files['src/app.js'] = '''const express = require('express');
const cors = require('cors');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Routes
app.get('/', (req, res) => {
    res.json({ message: 'API is running!' });
});

// API routes
app.use('/api/v1', require('./routes'));

// Error handling middleware
app.use((err, req, res, next) => {
    console.error(err.stack);
    res.status(500).json({ error: 'Something went wrong!' });
});

app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});
'''
        
        # Routes file
        files['src/routes/index.js'] = '''const express = require('express');
const router = express.Router();

// Sample route
router.get('/health', (req, res) => {
    res.json({ status: 'healthy', timestamp: new Date().toISOString() });
});

// Add your API routes here
router.use('/users', require('./users'));

module.exports = router;
'''
        
        # Users route example
        files['src/routes/users.js'] = '''const express = require('express');
const router = express.Router();

// Get all users
router.get('/', (req, res) => {
    // TODO: Implement user retrieval
    res.json({ users: [] });
});

// Create user
router.post('/', (req, res) => {
    // TODO: Implement user creation
    const { name, email } = req.body;
    res.status(201).json({ message: 'User created', user: { name, email } });
});

module.exports = router;
'''
        
        return files
    
    def _generate_fastapi_files(self, api_specs: Dict, database_schema: Dict) -> Dict[str, str]:
        """Generate FastAPI backend files."""
        files = {}
        
        # Main app file
        files['src/main.py'] = '''from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Hackathon API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class User(BaseModel):
    name: str
    email: str

class UserResponse(BaseModel):
    id: int
    name: str
    email: str

@app.get("/")
async def root():
    return {"message": "API is running!"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": "2024-01-01T00:00:00Z"}

@app.get("/api/v1/users", response_model=list[UserResponse])
async def get_users():
    # TODO: Implement user retrieval from database
    return []

@app.post("/api/v1/users", response_model=UserResponse)
async def create_user(user: User):
    # TODO: Implement user creation in database
    return UserResponse(id=1, name=user.name, email=user.email)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''
        
        return files
    
    def _generate_frontend_files(self, framework: str, design_specs) -> Dict[str, str]:
        """Generate frontend implementation files."""
        files = {}
        
        if framework.lower() == 'react':
            files.update(self._generate_react_files(design_specs))
        elif framework.lower() == 'vue':
            files.update(self._generate_vue_files(design_specs))
        
        return files
    
    def _generate_react_files(self, design_specs) -> Dict[str, str]:
        """Generate React frontend files."""
        files = {}
        
        # Main App component
        files['src/App.jsx'] = '''import React from 'react';
import './App.css';

function App() {
    return (
        <div className="App">
            <header className="App-header">
                <h1>Hackathon Project</h1>
                <p>Welcome to your hackathon project!</p>
            </header>
            <main>
                <section>
                    <h2>Getting Started</h2>
                    <p>Edit src/App.jsx to customize this page.</p>
                </section>
            </main>
        </div>
    );
}

export default App;
'''
        
        # Main entry point
        files['src/main.jsx'] = '''import React from 'react';
import ReactDOM from 'react-dom/client';
import App from './App.jsx';
import './index.css';

ReactDOM.createRoot(document.getElementById('root')).render(
    <React.StrictMode>
        <App />
    </React.StrictMode>,
);
'''
        
        # Basic CSS
        files['src/App.css'] = '''/* App Styles */
.App {
    text-align: center;
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

.App-header {
    background-color: #282c34;
    padding: 40px;
    color: white;
    border-radius: 8px;
    margin-bottom: 20px;
}

.App-header h1 {
    margin: 0 0 10px 0;
    font-size: 2.5rem;
}

main {
    text-align: left;
}

section {
    margin-bottom: 30px;
    padding: 20px;
    border: 1px solid #ddd;
    border-radius: 8px;
}

h2 {
    color: #333;
    border-bottom: 2px solid #007bff;
    padding-bottom: 10px;
}
'''
        
        # Vite config
        files['vite.config.js'] = '''import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig({
    plugins: [react()],
    server: {
        port: 3000,
        proxy: {
            '/api': {
                target: 'http://localhost:8000',
                changeOrigin: true
            }
        }
    }
});
'''
        
        return files
    
    def _generate_dockerfile(self, tech_stack: Dict) -> str:
        """Generate Dockerfile."""
        backend = tech_stack.get('backend', [])
        
        if 'Node.js' in str(backend) or 'Express' in str(backend):
            return '''FROM node:18-alpine

WORKDIR /app

COPY package*.json ./
RUN npm ci --only=production

COPY . .

EXPOSE 3000

CMD ["npm", "start"]
'''
        elif 'Python' in str(backend) or 'FastAPI' in str(backend):
            return '''FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
'''
        
        return '''# Add Dockerfile content based on your technology stack
FROM alpine:latest
CMD ["echo", "Configure Dockerfile for your stack"]
'''
    
    def _generate_docker_compose(self, project_name: str, tech_stack: Dict) -> str:
        """Generate docker-compose.yml file."""
        service_name = project_name.lower().replace(' ', '-')
        database = tech_stack.get('database', [])
        
        compose = f'''version: '3.8'

services:
  {service_name}:
    build: .
    ports:
      - "3000:3000"
    environment:
      - NODE_ENV=development
    depends_on:
      - database
    volumes:
      - .:/app
      - /app/node_modules

'''
        
        if 'PostgreSQL' in str(database):
            compose += '''  database:
    image: postgres:15
    environment:
      - POSTGRES_DB=hackathon_db
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

volumes:
  postgres_data:
'''
        elif 'MongoDB' in str(database):
            compose += '''  database:
    image: mongo:7
    environment:
      - MONGO_INITDB_ROOT_USERNAME=admin
      - MONGO_INITDB_ROOT_PASSWORD=password
    ports:
      - "27017:27017"
    volumes:
      - mongo_data:/data/db

volumes:
  mongo_data:
'''
        
        return compose
    
    def _generate_env_example(self, tech_stack: Dict, database_schema: Dict) -> str:
        """Generate .env.example file."""
        env_vars = [
            "# Environment Configuration",
            "NODE_ENV=development",
            "PORT=3000",
            "",
            "# Database Configuration"
        ]
        
        database = tech_stack.get('database', [])
        if 'PostgreSQL' in str(database):
            env_vars.extend([
                "DATABASE_URL=postgresql://postgres:password@localhost:5432/hackathon_db",
                "DB_HOST=localhost",
                "DB_PORT=5432",
                "DB_NAME=hackathon_db",
                "DB_USER=postgres",
                "DB_PASSWORD=password"
            ])
        elif 'MongoDB' in str(database):
            env_vars.extend([
                "MONGODB_URI=mongodb://admin:password@localhost:27017/hackathon_db?authSource=admin",
                "MONGODB_DB_NAME=hackathon_db"
            ])
        
        env_vars.extend([
            "",
            "# API Configuration",
            "JWT_SECRET=your-super-secret-jwt-key-here",
            "API_VERSION=v1",
            "",
            "# External Services",
            "# Add your API keys here"
        ])
        
        return '\n'.join(env_vars)
    
    def _generate_readme(self, project_name: str, architecture: Dict, tech_stack: Dict) -> str:
        """Generate README.md file."""
        return f'''# {project_name}

## Overview
This is a hackathon project built with {', '.join(tech_stack.get('backend', []))} backend and {', '.join(tech_stack.get('frontend', []))} frontend.

## Architecture
- **Pattern**: {architecture.get('architecture_pattern', 'Not specified')}
- **Frontend**: {', '.join(tech_stack.get('frontend', []))}
- **Backend**: {', '.join(tech_stack.get('backend', []))}
- **Database**: {', '.join(tech_stack.get('database', []))}
- **Infrastructure**: {', '.join(tech_stack.get('infrastructure', []))}

## Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+ (if using Python backend)
- Docker (optional)

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd {project_name.lower().replace(' ', '-')}
```

2. Install dependencies:
```bash
npm install
# or if using Python
pip install -r requirements.txt
```

3. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Start the development server:
```bash
npm run dev
# or for Python
uvicorn src.main:app --reload
```

### Using Docker

```bash
docker-compose up --build
```

## API Documentation

The API is available at `/api/v1/` with the following endpoints:

- `GET /health` - Health check
- `GET /api/v1/users` - List users
- `POST /api/v1/users` - Create user

## Development

### Project Structure

```
src/
├── components/     # React components (if using React)
├── routes/         # API routes
├── models/         # Data models
├── middleware/     # Express middleware
└── utils/          # Utility functions
```

### Testing

```bash
npm test
```

## Deployment

1. Build the project:
```bash
npm run build
```

2. Deploy using your preferred platform (Vercel, Netlify, AWS, etc.)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details

---
*Generated by Hackathon in a Box*
'''
    
    def _create_github_repository(self, project_name: str, implementation_files: Dict[str, str]) -> str:
        """Create GitHub repository and upload files."""
        if not self.github_adapter.available:
            logger.info("GitHub not available - skipping repository creation")
            return None
        
        # Create repository
        repo_name = project_name.lower().replace(' ', '-') + '-hackathon'
        repo_url = self.github_adapter.create_repository(
            name=repo_name,
            description=f"Hackathon project: {project_name}",
            private=False
        )
        
        if repo_url:
            # Upload files
            self.github_adapter.upload_files(
                repo_name=repo_name,
                files=implementation_files,
                commit_message="Initial hackathon project setup"
            )
        
        return repo_url
    
    async def _create_deployment_configuration(self, project_name: str, architecture: Dict) -> Dict[str, Any]:
        """Create deployment configuration."""
        system_prompt = self._create_system_prompt(
            "You are a DevOps engineer creating deployment configurations.",
            f"""
Project: {project_name}
Architecture: {architecture.get('architecture_pattern', 'monolith')}
Technology Stack: {architecture.get('technology_stack', {})}

Create deployment configurations for:
- Production environment
- Staging environment
- CI/CD pipeline
- Monitoring and logging
- Health checks

Respond with valid JSON in this format:
{{
    "deployment_platforms": ["Vercel", "AWS", "Docker"],
    "environment_configs": {{
        "production": {{
            "url": "https://project.com",
            "database": "production database config",
            "scaling": "auto-scaling configuration"
        }},
        "staging": {{
            "url": "https://staging.project.com",
            "database": "staging database config"
        }}
    }},
    "cicd_pipeline": {{
        "trigger": "git push to main",
        "steps": ["test", "build", "deploy"],
        "platforms": ["GitHub Actions", "Vercel"]
    }},
    "monitoring": {{
        "health_checks": ["/health", "/api/health"],
        "metrics": ["response_time", "error_rate"],
        "logging": "structured logging with timestamps"
    }},
    "files": {{
        "vercel.json": "vercel configuration",
        ".github/workflows/deploy.yml": "github actions workflow"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create deployment configuration for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        deployment_config = self._extract_json_from_response(response.content)
        
        # Generate actual configuration files
        files = {}
        
        # Vercel configuration
        files['vercel.json'] = json.dumps({
            "version": 2,
            "builds": [
                {"src": "src/main.py", "use": "@vercel/python"} if 'Python' in str(architecture.get('technology_stack', {}).get('backend', [])) 
                else {"src": "src/app.js", "use": "@vercel/node"}
            ],
            "routes": [
                {"src": "/api/(.*)", "dest": "/src/main.py" if 'Python' in str(architecture.get('technology_stack', {}).get('backend', [])) else "/src/app.js"},
                {"src": "/(.*)", "dest": "/index.html"}
            ]
        }, indent=2)
        
        # GitHub Actions workflow
        files['.github/workflows/deploy.yml'] = '''name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: 18
      - run: npm ci
      - run: npm test

  deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: amondnet/vercel-action@v20
        with:
          vercel-token: ${{ secrets.VERCEL_TOKEN }}
          vercel-org-id: ${{ secrets.ORG_ID }}
          vercel-project-id: ${{ secrets.PROJECT_ID }}
          vercel-args: '--prod'
'''
        
        deployment_config['files'] = files
        return deployment_config
    
    async def _create_testing_strategy(self, project_name: str, architecture: Dict, api_specs: Dict) -> Dict[str, Any]:
        """Create testing strategy and test specifications."""
        system_prompt = self._create_system_prompt(
            "You are a QA engineer creating comprehensive testing strategies.",
            f"""
Project: {project_name}
API Endpoints: {[e.get('path') for e in api_specs.get('endpoints', [])]}
Technology Stack: {architecture.get('technology_stack', {})}

Create testing strategy including:
- Unit testing approach
- Integration testing
- API testing
- Frontend testing
- Performance testing
- Security testing

Respond with valid JSON in this format:
{{
    "testing_framework": {{
        "unit": "Jest/Pytest",
        "integration": "Supertest/FastAPI TestClient", 
        "e2e": "Cypress/Playwright",
        "api": "Postman/HTTPie"
    }},
    "test_categories": [
        {{
            "type": "unit",
            "description": "Test individual functions",
            "coverage_target": "80%",
            "tools": ["Jest", "React Testing Library"]
        }}
    ],
    "test_data": {{
        "fixtures": "sample data for testing",
        "mocks": "external service mocks",
        "factories": "data factories for tests"
    }},
    "ci_integration": {{
        "run_on": ["pull_request", "push_to_main"],
        "quality_gates": ["tests_pass", "coverage_80%"]
    }},
    "performance_benchmarks": {{
        "api_response_time": "< 200ms",
        "page_load_time": "< 2s",
        "concurrent_users": "100"
    }}
}}
"""
        )
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Create testing strategy for {project_name}")
        ]
        
        response = await self.llm.ainvoke(messages)
        return self._extract_json_from_response(response.content)
    
    # Helper methods
    def _get_primary_backend_framework(self, tech_stack: Dict) -> str:
        """Get the primary backend framework from tech stack."""
        backend = tech_stack.get('backend', [])
        if not backend:
            return None
        
        # Return the first framework found
        for framework in backend:
            if framework.lower() in ['express', 'node.js', 'fastapi', 'python', 'django', 'flask']:
                return framework
        
        return backend[0] if backend else None
    
    def _get_primary_frontend_framework(self, tech_stack: Dict) -> str:
        """Get the primary frontend framework from tech stack."""
        frontend = tech_stack.get('frontend', [])
        if not frontend:
            return None
        
        # Return the first framework found
        for framework in frontend:
            if framework.lower() in ['react', 'vue', 'angular', 'svelte']:
                return framework
        
        return frontend[0] if frontend else None
    
    # Documentation generation methods
    def _generate_architecture_document(self, architecture: Dict) -> str:
        """Generate architecture documentation."""
        return f"""# Software Architecture

## Architecture Pattern
{architecture.get('architecture_pattern', 'Not specified')}

## Technology Stack
{self._format_tech_stack(architecture.get('technology_stack', {}))}

## System Components
{self._format_components(architecture.get('system_components', []))}

## Data Flow
{architecture.get('data_flow', 'Data flow not specified')}

## Security Considerations
{self._format_list(architecture.get('security_considerations', []))}

## Scalability Plan
{architecture.get('scalability_plan', 'Scalability plan not specified')}

## Deployment Strategy
{architecture.get('deployment_strategy', 'Deployment strategy not specified')}

## Development Priorities
{self._format_list(architecture.get('development_priorities', []))}

---
*Generated by Hackathon in a Box Developer Agent*
"""
    
    def _generate_api_documentation(self, api_specs: Dict) -> str:
        """Generate API documentation."""
        content = f"""# API Documentation

## Base URL
{api_specs.get('base_url', '/api/v1')}

## Authentication
{self._format_authentication(api_specs.get('authentication', {}))}

## Endpoints

"""
        
        for endpoint in api_specs.get('endpoints', []):
            content += f"""### {endpoint.get('path', 'Unknown path')}
**Methods**: {', '.join(endpoint.get('methods', []))}
**Description**: {endpoint.get('description', 'No description')}
**Authentication Required**: {endpoint.get('authentication_required', False)}

**Request Schema**:
```json
{json.dumps(endpoint.get('request_schema', {}), indent=2)}
```

**Response Schema**:
```json
{json.dumps(endpoint.get('response_schema', {}), indent=2)}
```

---
"""
        
        content += f"""
## Error Handling
{self._format_error_handling(api_specs.get('error_handling', {}))}

## Rate Limiting
{api_specs.get('rate_limiting', 'Not specified')}

## CORS Policy
{api_specs.get('cors_policy', 'Not specified')}

## Data Validation
{api_specs.get('data_validation', 'Not specified')}

---
*Generated by Hackathon in a Box Developer Agent*
"""
        return content
    
    def _generate_database_documentation(self, database_schema: Dict) -> str:
        """Generate database documentation."""
        content = f"""# Database Schema

## Database Type
{database_schema.get('database_type', 'Not specified')}

## Tables

"""
        
        for table in database_schema.get('tables', []):
            content += f"""### {table.get('name', 'Unnamed Table')}

#### Columns
"""
            for column in table.get('columns', []):
                constraints = ', '.join(column.get('constraints', []))
                content += f"- **{column.get('name', 'unknown')}**: {column.get('type', 'unknown')} {constraints}\n"
            
            content += f"""
#### Indexes
{self._format_list(table.get('indexes', []))}

#### Relationships
"""
            for rel in table.get('relationships', []):
                content += f"- {rel.get('type', 'unknown')} with {rel.get('table', 'unknown')} via {rel.get('foreign_key', 'unknown')}\n"
            
            content += "\n---\n"
        
        content += f"""
## Data Relationships
{database_schema.get('data_relationships', 'Not specified')}

## Performance Considerations
{self._format_list(database_schema.get('performance_considerations', []))}

## Migration Strategy
{database_schema.get('migration_strategy', 'Not specified')}

## Seed Data Requirements
{database_schema.get('seed_data', 'Not specified')}

---
*Generated by Hackathon in a Box Developer Agent*
"""
        return content
    
    def _generate_testing_documentation(self, testing_strategy: Dict) -> str:
        """Generate testing documentation."""
        content = "# Testing Strategy\n\n"
        
        # Testing frameworks
        frameworks = testing_strategy.get('testing_framework', {})
        content += "## Testing Frameworks\n"
        for category, framework in frameworks.items():
            content += f"- **{category.title()}**: {framework}\n"
        content += "\n"
        
        # Test categories
        content += "## Test Categories\n\n"
        for category in testing_strategy.get('test_categories', []):
            content += f"""### {category.get('type', 'Unknown').title()} Tests
**Description**: {category.get('description', 'No description')}
**Coverage Target**: {category.get('coverage_target', 'Not specified')}
**Tools**: {', '.join(category.get('tools', []))}

"""
        
        # Test data
        test_data = testing_strategy.get('test_data', {})
        content += "## Test Data\n"
        for key, value in test_data.items():
            content += f"- **{key.title()}**: {value}\n"
        content += "\n"
        
        # CI integration
        ci = testing_strategy.get('ci_integration', {})
        content += f"""## CI Integration
**Run On**: {', '.join(ci.get('run_on', []))}
**Quality Gates**: {', '.join(ci.get('quality_gates', []))}

"""
        
        # Performance benchmarks
        perf = testing_strategy.get('performance_benchmarks', {})
        content += "## Performance Benchmarks\n"
        for metric, target in perf.items():
            content += f"- **{metric.replace('_', ' ').title()}**: {target}\n"
        
        content += "\n---\n*Generated by Hackathon in a Box Developer Agent*"
        return content
    
    def _generate_setup_instructions(self, architecture: Dict, deployment_config: Dict) -> str:
        """Generate setup instructions."""
        tech_stack = architecture.get('technology_stack', {})
        
        return f"""# Setup Instructions

## Prerequisites
- Node.js 18+ (if using Node.js backend)
- Python 3.11+ (if using Python backend)
- Docker (optional but recommended)
- Git

## Local Development Setup

### 1. Clone Repository
```bash
git clone <repository-url>
cd project-directory
```

### 2. Environment Configuration
```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Install Dependencies

#### Frontend ({', '.join(tech_stack.get('frontend', []))})
```bash
npm install
```

#### Backend ({', '.join(tech_stack.get('backend', []))})
```bash
# For Node.js
npm install

# For Python
pip install -r requirements.txt
```

### 4. Database Setup
{self._format_database_setup(tech_stack.get('database', []))}

### 5. Start Development Servers
```bash
# Backend
npm run dev
# or for Python
uvicorn src.main:app --reload

# Frontend (in separate terminal)
npm run dev
```

## Docker Setup (Alternative)
```bash
docker-compose up --build
```

## Deployment

### Production Deployment
{self._format_deployment_steps(deployment_config)}

### Environment Variables
Make sure to set the following environment variables in production:
- `NODE_ENV=production`
- `DATABASE_URL=<your-production-database-url>`
- `JWT_SECRET=<secure-random-string>`

## Testing
```bash
# Run all tests
npm test

# Run with coverage
npm run test:coverage
```

## Troubleshooting

### Common Issues
1. **Port already in use**: Change the port in .env file
2. **Database connection failed**: Check database credentials and ensure database is running
3. **Module not found**: Run `npm install` or `pip install -r requirements.txt`

### Getting Help
- Check the logs for error messages
- Ensure all prerequisites are installed
- Verify environment variables are set correctly

---
*Generated by Hackathon in a Box Developer Agent*
"""
    
    # Helper formatting methods
    def _format_tech_stack(self, tech_stack: Dict) -> str:
        """Format technology stack information."""
        content = ""
        for category, technologies in tech_stack.items():
            content += f"\n### {category.title()}\n"
            if isinstance(technologies, list):
                content += self._format_list(technologies) + "\n"
            else:
                content += f"- {technologies}\n"
        return content
    
    def _format_components(self, components: list) -> str:
        """Format system components."""
        if not components:
            return "No components specified"
        
        content = ""
        for comp in components:
            content += f"""
### {comp.get('name', 'Unnamed Component')}
- **Purpose**: {comp.get('purpose', 'Not specified')}
- **Technology**: {comp.get('technology', 'Not specified')}
- **Dependencies**: {', '.join(comp.get('dependencies', []))}
"""
        return content
    
    def _format_authentication(self, auth: Dict) -> str:
        """Format authentication information."""
        if not auth:
            return "Authentication not specified"
        
        return f"""
- **Type**: {auth.get('type', 'Not specified')}
- **Implementation**: {auth.get('implementation', 'Not specified')}
"""
    
    def _format_error_handling(self, error_handling: Dict) -> str:
        """Format error handling information."""
        if not error_handling:
            return "Error handling not specified"
        
        content = f"""
**Error Codes**: {', '.join(error_handling.get('error_codes', []))}

**Error Format**:
```json
{json.dumps(error_handling.get('error_format', {}), indent=2)}
```
"""
        return content
    
    def _format_database_setup(self, databases: list) -> str:
        """Format database setup instructions."""
        if not databases:
            return "No database specified"
        
        if 'PostgreSQL' in databases:
            return """
#### PostgreSQL Setup
```bash
# Using Docker
docker run --name postgres -e POSTGRES_PASSWORD=password -p 5432:5432 -d postgres:15

# Or install locally and create database
createdb hackathon_db
```
"""
        elif 'MongoDB' in databases:
            return """
#### MongoDB Setup
```bash
# Using Docker
docker run --name mongo -p 27017:27017 -d mongo:7

# Or install locally
# MongoDB will create database automatically
```
"""
        elif 'SQLite' in databases:
            return """
#### SQLite Setup
```bash
# SQLite database will be created automatically
# No additional setup required
```
"""
        
        return f"Setup instructions for {', '.join(databases)} not specified"
    
    def _format_deployment_steps(self, deployment_config: Dict) -> str:
        """Format deployment steps."""
        platforms = deployment_config.get('deployment_platforms', [])
        
        if 'Vercel' in platforms:
            return """
#### Deploy to Vercel
```bash
npm install -g vercel
vercel --prod
```
"""
        elif 'AWS' in platforms:
            return """
#### Deploy to AWS
```bash
# Configure AWS CLI
aws configure

# Deploy using your preferred method (ECS, Lambda, etc.)
```
"""
        elif 'Docker' in platforms:
            return """
#### Deploy with Docker
```bash
docker build -t your-app .
docker run -p 3000:3000 your-app
```
"""
        
        return "Deployment steps not specified"
    
    def _format_list(self, items: list) -> str:
        """Format a list as markdown bullet points."""
        if not items:
            return "- None specified"
        return '\n'.join(f"- {item}" for item in items)
