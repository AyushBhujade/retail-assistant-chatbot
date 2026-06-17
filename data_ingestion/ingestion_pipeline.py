import os
import pandas as pd
from dotenv import load_dotenv
from typing import List,Tuple
from langchain_astradb import AstraDBVectorStore
from utils.model_loader import ModelLoader
from config.config_loader import load_config

class DataIngestion:
    
    def __init__(self):
        print("initializing dataingestion pipeline...")
        self.model_loader=ModelLoader()
        self._load_env_variables()
        self.csv_path=self._get_csv_path()
        self.product_data=self._load_csv()
        self.config=load_config()
    
    def _load_env_variables(self):
        load_dotenv()
        required_vars=["GOOGLE_API_KEY","ASTRA_DB_APPLICATION_TOKEN","ASTRA_DB_API_ENDPOINT","ASTRA_DB_KEYSPACE"]
        
        missing_vars=[var for var in required_vars if os.getenv(var)is None]
        if missing_vars:
            raise EnvironmentError(f"missing environment variables: {missing_vars}")
        
        self.GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
        self.ASTRA_DB_APPLICATION_TOKEN=os.getenv("ASTRA_DB_APPLICATION_TOKEN")
        self.ASTRA_DB_API_ENDPOINT=os.getenv("ASTRA_DB_API_ENDPOINT")
        self.ASTRA_DB_KEYSPACE=os.getenv("ASTRA_DB_KEYSPACE")
        
    
    def _get_csv_path(self):
        current_dir=os.getcwd()
        csv_path=os.path.join(current_dir,'data','sales_data.csv')
        
        if not os.path.exists(csv_path):
            raise FileNotFoundError(f"csv file not found at: {csv_path}")
        
        return csv_path
    
    def _load_csv(self):
        self.df=pd.read_csv(self.csv_path)
        return self.df
    
    def transform_data(self):
        print("feature transformation....")
        self.df['sale']=self.df['Units Sold']*self.df['Price']
        self.dataset=self.df.groupby(['Date','Region','Weather Condition','Seasonality','Category']).agg(
                                {"Units Sold":'sum',
                                "sale":'sum',
                                "Demand":'sum',
                                "Units Ordered":'sum',
                                "Inventory Level":'mean',
                                
                                }
                            ).reset_index()
    def convert_row(self,row):
        text = (
            f"Date: {row['Date']}. "
            f"Store located in the {row['Region']} region "
            f"recorded data under the category of {row['Category']}. "
            f"Inventory Level was {row['Inventory Level']}. "
            f"Units Sold: {row['Units Sold']}. "
            f"Units Ordered: {row['Units Ordered']}. "
            f"sale of the product: {row['sale']}. "
            f"Weather Condition: {row['Weather Condition']}. "
            f"Seasonality: {row['Seasonality']}. "
            f"Estimated Demand: {row['Demand']}. "
        )
        return text 
    def data_transformation(self):
        print("data transformation is appling...")
        self.texts=self.dataset.apply(self.convert_row,axis=1).tolist()
        return self.texts
    
    def store_in_vector_db(self):
        
        collection_name=self.config['astra_db']['collection_name']
        vector_store=AstraDBVectorStore(
            embedding=self.model_loader.load_embeddings(),
            collection_name=collection_name,
            api_endpoint=self.ASTRA_DB_API_ENDPOINT,
            token=self.ASTRA_DB_APPLICATION_TOKEN,
            namespace=self.ASTRA_DB_KEYSPACE
        )
        print('storing data to the vector database...')
        for i in range(0, len(self.texts), 19):
            batch = self.texts[i : i + 19]
            inserted_ids=vector_store.add_texts(batch)
        print(f"succesfully inserted {len(inserted_ids)} documents")
        return vector_store,inserted_ids
        
    def run_pipeline(self):
        self.transform_data()
        self.data_transformation()
        self.store_in_vector_db()

if __name__=='__main__':
    ingestion=DataIngestion()
    ingestion.run_pipeline()
        