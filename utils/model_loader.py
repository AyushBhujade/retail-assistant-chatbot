import os
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from config.config_loader import load_config

class ModelLoader:
    
    def __init__(self):
        load_dotenv()
        self._validate_env()
        self.config=load_config()
        
    def _validate_env(self):
        required_vars=["GOOGLE_API_KEY"]
        missing_var=[var for var in required_vars if not os.getenv(var)]
        if missing_var:
            raise EnvironmentError(f"missing environment variables: {missing_var}")
        
    def load_embeddings(self):
        print("loading embedding model")
        model_name=self.config['embedding_model']['model_name']
        return GoogleGenerativeAIEmbeddings(model=model_name)
    
    def load_llm(self):
        print("loading llm model")
        model_name=self.config['llm']['model_name']
        return ChatGoogleGenerativeAI(model="gemini-2.5-pro")
        