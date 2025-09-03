import pandas as pd 
import os
from sqlalchemy import create_engine
import logging 
logging.basicConfig(
    filename= "logs/ingestion_db.log",
    level = logging.DEBUG,
    format = "%(asctime)s-%(levelname)s-%(message)s",
    filemode="a"
)
engine = create_engine('mysql+pymysql://root:pasha%40%401122@localhost/inventory')


def ingest_db(df, table_name, engine):
    ''' this function will ingest the databaseinto database table '''
    df.to_sql(table_name, con= engine, if_exists='replace', index= False)


def load_raw_data():
    ''' this function will load the csv as dataframe and ingest into db'''    
    start = time.time()
    for file in os.listdir('project/project_18_7'):
        if '.csv' in file:
            df= pd.read_csv('project/project_18_7/'+file)
            logging.info(f'Ingesting {file}in db')
            ingest_db(df, file[:-4],engine )
    end = time.time()
    total_time = (end-start)/60
    logging.info('...............Ingestion complete............')
    logging.info(f'ntotal time taken: {total_time} minutes')

if __name__== '__main__':
    load_raw_data()
    