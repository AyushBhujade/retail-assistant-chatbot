from langchain_astradb import AstraDBVectorStore
from dotenv import load_dotenv
import os
import pandas as pd
from data_ingestion.data_transform import data_converter
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
ASTRA_DB_APPLICATION_TOKEN=os.getenv("ASTRA_DB_APPLICATION_TOKEN")
ASTRA_DB_API_ENDPOINT=os.getenv("ASTRA_DB_API_ENDPOINT")
ASTRA_DB_KEYSPACE=os.getenv("ASTRA_DB_KEYSPACE")

os.environ['GOOGLE_API_KEY']=GOOGLE_API_KEY
os.environ['ASTRA_DB_APPLICATION_TOKEN']=ASTRA_DB_APPLICATION_TOKEN
os.environ['ASTRA_DB_API_ENDPOINT']=ASTRA_DB_API_ENDPOINT
os.environ['ASTRA_DB_KEYSPACE']=ASTRA_DB_KEYSPACE

class ingest_data:
    def __init__(self):
        print("data ingestion class has init...")
        self.embeddings=GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
        self.converter=data_converter()
        
        
    def data_ingestion(self,status="abc"):
        vector_store=AstraDBVectorStore(
            embedding=self.embeddings,
            collection_name="inventory_chatbot",
            api_endpoint=ASTRA_DB_API_ENDPOINT,
            token=ASTRA_DB_APPLICATION_TOKEN,
            namespace=ASTRA_DB_KEYSPACE
        )
        storage=status
        
        if storage==None:
            self.converter.feature_transformation()
            texts=self.converter.data_transformation()
            for i in range(0, len(texts), 19):
                batch = texts[i : i + 19]
                inserted_ids=vector_store.add_texts(batch)
        else:
            return vector_store
        
        return vector_store,inserted_ids
    
if __name__=='__main__':
    data_ingestion=ingest_data()
    vstore=data_ingestion.data_ingestion()
    ans=vstore.similarity_search("what is the sale of date 2022-01-01 and the weather condition is sunny")
    print(ans)