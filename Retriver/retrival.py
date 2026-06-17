from langchain_astradb import AstraDBVectorStore
from typing import List
from config.config_loader import load_config
from utils.model_loader import ModelLoader
from dotenv import load_dotenv
import os

class Retriever:
    def __init__(self):
        self.model_loader=ModelLoader()
        self.config=load_config()
        self._load_env_variable()
        self.vstore=None
        self.retriever=None
    def _load_env_variable(self):
        load_dotenv()
        required_vars=["GOOGLE_API_KEY","ASTRA_DB_APPLICATION_TOKEN","ASTRA_DB_API_ENDPOINT","ASTRA_DB_KEYSPACE"]
        
        missing_vars=[var for var in required_vars if os.getenv(var)is None]
        if missing_vars:
            raise EnvironmentError(f"missing environment variables: {missing_vars}")
        
        self.GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
        self.ASTRA_DB_APPLICATION_TOKEN=os.getenv("ASTRA_DB_APPLICATION_TOKEN")
        self.ASTRA_DB_API_ENDPOINT=os.getenv("ASTRA_DB_API_ENDPOINT")
        self.ASTRA_DB_KEYSPACE=os.getenv("ASTRA_DB_KEYSPACE")
        
    def create_retriever(self):
        if not self.vstore:
            collection_name=self.config['astra_db']['collection_name']
            
            self.vstore=AstraDBVectorStore(
            embedding=self.model_loader.load_embeddings(),
            collection_name=collection_name,
            api_endpoint=self.ASTRA_DB_API_ENDPOINT,
            token=self.ASTRA_DB_APPLICATION_TOKEN,
            namespace=self.ASTRA_DB_KEYSPACE
        )
        
        if not self.retriever:
            top_k=self.config['retriever']['top_k'] if "retriever" in self.config else 3
            self.retriever=self.vstore.as_retriever(search_kwargs={"k":top_k})
            print("retriever loaded successfully")
        return self.retriever
    def call_retriever(self,query:str):
        self.retriever=self.create_retriever()
        output=self.retriever.invoke(query)
        return output
    
 
if __name__=='__main__':
    retrieval=Retriever()
    user_query="what is the sale where category is clothing and wheather is rainy."
    result=retrieval.call_retriever(user_query)
    print(result)