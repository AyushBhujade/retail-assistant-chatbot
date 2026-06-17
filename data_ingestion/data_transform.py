import pandas as pd
import numpy as np

class data_converter:
    def __init__(self):
        print("data_converter init started")
        self.df=pd.read_csv(r"C:\Users\91932\Desktop\chatbot\data\sales_data.csv")
        
    def feature_transformation(self):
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
        texts=self.dataset.apply(self.convert_row,axis=1).tolist()
        return texts
    
if __name__=='__main__':
    converter=data_converter()
    converter.feature_transformation()
    texts=converter.data_transformation()
    print(texts[0])
       
    
    

    