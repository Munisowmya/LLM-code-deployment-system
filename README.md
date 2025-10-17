# LLM Code Deployment System

A comprehensive system for automated application building, deployment, and evaluation using Large Language Models. This system allows students to submit app briefs, automatically generates and deploys applications to GitHub Pages, and performs comprehensive evaluation including static, dynamic, and LLM-based checks.

## 🚀 Features

- **Automated App Generation**: Uses LLM to generate complete web applications from natural language briefs
- **GitHub Integration**: Automatically creates repositories, pushes code, and enables GitHub Pages
- **Multi-Round Evaluation**: Supports initial build (Round 1) and revision (Round 2) phases
- **Comprehensive Testing**: Static checks, dynamic Playwright tests, and LLM-based code quality evaluation
- **Template System**: Parametrizable task templates for consistent evaluation
- **Secret Management**: Secure student authentication system
- **Background Processing**: Asynchronous task processing for scalability

## 📋 Project Overview

This system implements the complete LLM Code Deployment workflow:

### For Students
1. **Build**: Receive app briefs, generate applications, deploy to GitHub Pages
2. **Revise**: Update applications based on feedback and new requirements

### For Instructors
1. **Evaluate**: Run automated checks on student submissions
2. **Manage**: Handle task distribution and result collection

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Student API   │    │  Evaluation API  │    │  GitHub Pages   │
│                 │    │                  │    │                 │
│  /api/build     │◄──►│  /evaluate       │    │  Deployed Apps  │
│  /api/revise    │    │                  │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │
         ▼                       ▼
┌─────────────────┐    ┌──────────────────┐
│  LLM Service    │    │  Evaluation      │
│                 │    │  Scripts         │
│  App Generation │    │                  │
│  Code Quality   │    │  Static Checks   │
└─────────────────┘    │  Dynamic Tests   │
                       │  LLM Evaluation  │
                       └──────────────────┘
```

## 🛠️ Quick Start (PowerShell)

Run these from the project root in Windows PowerShell:

1) Create .env and fill values

```powershell
Copy-Item env.example .env
# Edit .env and set:
# GITHUB_TOKEN=...   (scopes: repo, workflow)
# GITHUB_USERNAME=your_github_username
# OPENAI_API_KEY=...
# DATABASE_URL=sqlite:///./llm_deployment.db
```

2) Install dependencies

```powershell
pip install -r requirements.txt
# If you plan to run evaluate.py dynamic checks:
# playwright install
```

3) Initialize the database

```powershell
python scripts/init_db.py
```

4) Add your student secret

```powershell
@"timestamp,email,endpoint,secret
2024-01-01T00:00:00Z,YOUREMAIL@iitm.ac.in,http://127.0.0.1:8000/api/build,YourSecret123
"@ | Out-File -FilePath .\student_submission.csv -Encoding UTF8

python scripts/setup_secrets.py --load-csv student_submission.csv
python scripts/setup_secrets.py --list
```

5) Start the API

```powershell
python -c "import uvicorn; uvicorn.run('app.main:app', host='127.0.0.1', port=8000, reload=True)"
# Open http://127.0.0.1:8000 and http://127.0.0.1:8000/docs
```

6) Trigger a build request

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/build" -Method POST -ContentType "application/json" -Body ('{"email":"YOUREMAIL@iitm.ac.in","secret":"YourSecret123","task":"demo-task-001","round":"1","nonce":"' + [guid]::NewGuid().ToString() + '","brief":"Hello world app","checks":["Repo has MIT license"],"evaluation_url":"http://127.0.0.1:8000/evaluate","attachments":[]}')
```

If successful, you will see `{ "status": "accepted" }`. Watch the API console for GitHub repo creation and Pages deployment logs.

## 🛠️ Installation

### Prerequisites

- Python 3.8+
- Git
- GitHub Personal Access Token
- OpenAI API Key
- PostgreSQL (optional, SQLite supported)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd llm-code-deployment
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install Playwright browsers**
   ```bash
   playwright install
   ```

4. **Configure environment**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Initialize database**
   ```bash
   python scripts/init_db.py
   ```

6. **Setup student secrets**
   ```bash
   python scripts/setup_secrets.py --load-csv scripts/sample_submissions.csv
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file with the following variables:

```env
# GitHub Configuration
GITHUB_TOKEN=your_github_personal_access_token
GITHUB_USERNAME=your_github_username

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key

# Database Configuration
DATABASE_URL=sqlite:///./llm_deployment.db
# or PostgreSQL: postgresql://user:password@localhost:5432/llm_deployment

# Application Configuration
SECRET_KEY=your_secret_key_here
HOST=0.0.0.0
PORT=8000
```

### GitHub Setup

1. Create a GitHub Personal Access Token with these permissions:
   - `repo` (Full control of private repositories)
   - `workflow` (Update GitHub Action workflows)

2. Ensure your GitHub username is correctly configured

### OpenAI Setup

1. Obtain an OpenAI API key from [OpenAI Platform](https://platform.openai.com)
2. Ensure you have sufficient credits for GPT-4 API calls

## 🚀 Usage

### Starting the API Server

```bash
python -m app.main
# or
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### API Endpoints

#### Build Application (Round 1)
```bash
curl -X POST http://localhost:8000/api/build \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "secret": "student_secret",
    "task": "captcha-solver-abc123",
    "round": "1",
    "nonce": "uuid-here",
    "brief": "Create a captcha solver that handles ?url=...",
    "checks": ["Repo has MIT license", "README.md is professional"],
    "evaluation_url": "https://example.com/notify",
    "attachments": []
  }'
```

#### Revise Application (Round 2)
```bash
curl -X POST http://localhost:8000/api/revise \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "secret": "student_secret",
    "task": "captcha-solver-abc123",
    "round": "2",
    "nonce": "uuid-here",
    "brief": "Add support for SVG images",
    "checks": ["Handles SVG format", "Error handling improved"],
    "evaluation_url": "https://example.com/notify",
    "attachments": []
  }'
```

#### Evaluation Endpoint
```bash
curl -X POST http://localhost:8000/evaluate \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "task": "captcha-solver-abc123",
    "round": "1",
    "nonce": "uuid-here",
    "repo_url": "https://github.com/user/repo",
    "commit_sha": "abc123",
    "pages_url": "https://user.github.io/repo/"
  }'
```

### Running Evaluation Scripts

#### Round 1 Processing
```bash
python scripts/round1.py \
  --submissions scripts/sample_submissions.csv \
  --tasks-db tasks.db \
  --evaluation-url http://localhost:8000/evaluate
```

#### Repository Evaluation
```bash
python scripts/evaluate.py \
  --repos-db repos.db \
  --results-db results.db \
  --openai-key $OPENAI_API_KEY \
  --github-token $GITHUB_TOKEN
```

#### Round 2 Processing
```bash
python scripts/round2.py \
  --repos-db repos.db \
  --results-db results.db \
  --tasks-db tasks.db \
  --evaluation-url http://localhost:8000/evaluate
```

## 📊 Task Templates

The system includes several built-in task templates:

### 1. Sum of Sales
- **Round 1**: Create a page that sums CSV data and displays total sales
- **Round 2**: Add filtering, currency conversion, or detailed breakdowns

### 2. Markdown to HTML
- **Round 1**: Convert Markdown to HTML with syntax highlighting
- **Round 2**: Add tabs, URL loading, or live word counting

### 3. GitHub User Created
- **Round 1**: Fetch GitHub user creation date via API
- **Round 2**: Add status alerts, account age calculation, or caching

### Adding New Templates

1. Edit `app/task_templates.py`
2. Add your template to the `templates` dictionary
3. Include both `round1` and `round2` configurations
4. Use seeded parameters for consistent evaluation

## 🔍 Evaluation System

### Static Checks
- MIT License presence
- README.md quality and completeness
- Required file structure
- Code organization

### Dynamic Checks (Playwright)
- GitHub Pages accessibility
- Functional testing
- Task-specific requirements
- Performance validation

### LLM-Based Checks
- Code quality assessment
- Documentation quality
- Requirement compliance
- Best practices adherence

## 🗄️ Database Schema

### Tasks Table
- Stores all task requests and responses
- Tracks status codes and timestamps
- Links to evaluation results

### Repositories Table
- Stores repository metadata
- Tracks deployment information
- Links to evaluation results

### Results Table
- Stores evaluation scores and logs
- Detailed check results
- Reason codes and explanations

### Student Secrets Table
- Manages student authentication
- Stores endpoint URLs
- Secure secret validation

## 🧪 Testing

### Run Tests
```bash
pytest tests/
```

### Test Coverage
```bash
pytest --cov=app tests/
```

### Manual Testing
1. Start the API server
2. Use the provided sample submissions
3. Run evaluation scripts
4. Check GitHub Pages deployment

## 🚀 Deployment

### Docker Deployment
```bash
docker build -t llm-deployment .
docker run -p 8000:8000 --env-file .env llm-deployment
```

### Production Considerations
- Use PostgreSQL for production database
- Set up proper secret management
- Configure HTTPS and SSL certificates
- Implement rate limiting and monitoring
- Set up backup and recovery procedures

## 📝 API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Troubleshooting

### Common Issues

1. **GitHub API Rate Limits**
   - Implement proper rate limiting
   - Use authenticated requests efficiently

2. **OpenAI API Errors**
   - Check API key validity
   - Monitor usage and billing

3. **GitHub Pages Not Deploying**
   - Verify repository permissions
   - Check GitHub Actions workflow

4. **Database Connection Issues**
   - Verify database URL format
   - Check database server status

### Logs and Debugging

- Check application logs for detailed error messages
- Use debug mode: `uvicorn app.main:app --reload --log-level debug`
- Monitor GitHub API usage and limits
- Verify environment variable configuration

## 📞 Support

For issues and questions:
1. Check the troubleshooting section
2. Review the API documentation
3. Create an issue in the repository
4. Contact the development team

---

**Note**: This system is designed for educational purposes. Ensure proper security measures and compliance with institutional policies when deploying in production environments.
