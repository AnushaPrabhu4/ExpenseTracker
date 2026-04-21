This project runs a FastAPI application using uvicorn.

📦 Prerequisites

  Make sure you have the following installed:
    
    Python 3.8+
    pip

⚙️ Setup Instructions

    1. Create a Virtual Environment
      python3 -m venv venv
      
    2. Activate the Virtual Environment
        On macOS/Linux:
        source venv/bin/activate
        
    3. Install Dependencies
        pip install -r requirements.txt

    4. Run the Application
        uvicorn main:app --reload

🌐 Access the Application
  
  Once the server is running, open your browser and go to:

    App: http://127.0.0.1:8000
    Docs (Swagger UI): http://127.0.0.1:8000/docs
