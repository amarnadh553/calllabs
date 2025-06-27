from urllib.parse import quote_plus as urlquote
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
from dotenv import load_dotenv
import pandas as pd
import numpy as np
import logging
import os

# Load environment variables
# load_dotenv(os.path.join(os.getcwd(), 'calllabs', '.env'), override=True)
load_dotenv(r'C:\Users\Amarnadh\Documents\DATA_SCIENCE\GENAI\calllabs\calllabs\calllabs\.env', override=True)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def connection(method):
    def connect(name_ref, *args, **kwargs):
        connection = name_ref.develop_connection()
        if connection is not None:
            print(f"Opened DB connection for: {method.__name__}")
            try:
                kwargs.update({"connection": connection})
                result = method(name_ref, *args, **kwargs)
                connection.close()
                print(f"Closed DB connection for: {method.__name__}")
            except Exception as e:
                connection.close()
                print(f"Closed DB connection due to error in: {method.__name__}")
                raise e
            return result
        else:
            print(f"Failed to establish DB connection for: {method.__name__}")
    return connect


class Database:
    def __init__(self, **kwargs):
        self.host = kwargs.get("host", os.getenv("HOST"))
        self.database_name = kwargs.get("database_name", os.getenv("DATABASE"))
        self.user = kwargs.get("user", os.getenv("USER"))
        self.port = kwargs.get("port", os.getenv("PORT"))
        self.password = kwargs.get("password", os.getenv("PASSWORD"))
        self.driver = kwargs.get("driver", os.getenv("DRIVER"))
        self.echo = kwargs.get("echo", False)
        self.pool_size = kwargs.get("pool_size", 20)
        self.max_overflow = kwargs.get("max_overflow", 10)

        self.quoted_password = urlquote(self.password)
        self.con_string = f"{self.driver}://{self.user}:{self.quoted_password}@{self.host}:{self.port}/{self.database_name}"
        self.engine = None

    def develop_connection(self):
        if self.engine is None:
            try:
                logger.info("Establishing database engine...")
                self.engine = create_engine(
                    self.con_string,
                    echo=self.echo,
                    pool_size=self.pool_size,
                    max_overflow=self.max_overflow,
                    echo_pool=True)
            except Exception as e:
                logger.error(f"Could not create engine: {e}")
                return None
        try:
            return self.engine.connect()
        except Exception as e:
            logger.error(f"Connection failed: {e}")
            return None

    def validate_dataframe(self, df: pd.DataFrame):
        if df.isnull().any().any():
            raise ValueError("Data contains NULL values.")
        if df.duplicated().any():
            logger.warning("DataFrame contains duplicates.")
        return True

    @connection
    def read_table(self, **kwargs):
        query = kwargs.get("query")
        connection = kwargs.get("connection")
        df = pd.read_sql(query, con=connection)
        df.replace({np.nan: None}, inplace=True)
        return df

    @connection
    def insert_data_by_pandas(self, **kwargs):
        connection = kwargs.get("connection")
        table_name = kwargs.get("table")
        df = kwargs.get("df")
        if_exists = kwargs.get("if_exists", "append")
        self.validate_dataframe(df)
        df.to_sql(table_name, con=connection, if_exists=if_exists, index=False)
        return "Insert complete"

    @connection
    def insert_chunked(self, **kwargs):
        connection = kwargs.get("connection")
        table_name = kwargs.get("table")
        df = kwargs.get("df")
        chunk_size = kwargs.get("chunk_size", 1000)
        self.validate_dataframe(df)
        for i in range(0, len(df), chunk_size):
            df.iloc[i:i+chunk_size].to_sql(table_name, con=connection, if_exists="append", index=False)
        return "Chunked insert complete"

    @connection
    def execute_command(self, **kwargs):
        connection = kwargs.get("connection")
        query = kwargs.get("query")
        insert_many = kwargs.get("insert_many", False)
        con = self.engine.raw_connection()
        cursor = con.cursor()

        try:
            if isinstance(query, tuple):
                sql, params = query
                if insert_many:
                    cursor.executemany(sql, params)
                else:
                    cursor.execute(sql, params)
            else:
                cursor.execute(query)
            try:
                data = cursor.fetchall()
                result = data[0][0] if data else None
            except:
                result = None
            con.commit()
        except Exception as e:
            con.rollback()
            raise e
        finally:
            cursor.close()
        return result

    @connection
    def export_to_csv(self, **kwargs):
        query = kwargs.get("query")
        file_path = kwargs.get("file_path", "output.csv")
        connection = kwargs.get("connection")
        df = pd.read_sql(query, con=connection)
        df.to_csv(file_path, index=False)
        return f"Exported to {file_path}"

    @connection
    def list_tables(self, **kwargs):
        connection = kwargs.get("connection")
        inspector = inspect(self.engine)
        return inspector.get_table_names()

    @connection
    def describe_table(self, **kwargs):
        table = kwargs.get("table")
        connection = kwargs.get("connection")
        inspector = inspect(self.engine)
        return inspector.get_columns(table)

    @connection
    def run_transaction(self, **kwargs):
        connection = kwargs.get("connection")
        schema = kwargs.get("schema", None)
        operations = kwargs.get("operations", [])
        trans = connection.begin()
        try:
            for query in operations:
                connection.execute(text(query))
            trans.commit()
            return "Transaction committed"
        except Exception as e:
            trans.rollback()
            logger.error(f"Transaction failed: {e}")
            return "Transaction rolled back"

    @connection
    def upsert(self, **kwargs):
        """
        Perform an UPSERT operation (insert or update on conflict).
    
        Required kwargs:
            - table: table name
            - insert_columns: list of columns to insert
            - insert_values: list of tuples with values to insert
            - conflict_columns: list of columns on which conflict is detected (e.g. primary key or unique)
            - update_columns: list of columns to update if conflict occurs
        """
        connection = kwargs.get("connection")
        table = kwargs.get("table")
        schema = kwargs.get("schema", None)
        insert_columns = kwargs.get("insert_columns")  # e.g. ['id', 'name', 'age']
        insert_values = kwargs.get("insert_values")    # e.g. [(1, 'John', 30), (2, 'Jane', 25)]
        conflict_columns = kwargs.get("conflict_columns")  # e.g. ['id']
        update_columns = kwargs.get("update_columns")  # e.g. ['name', 'age']
    
        if not all([table, insert_columns, insert_values, conflict_columns, update_columns]):
            raise ValueError("Missing required parameters for upsert")
    
        # Build insert part
        cols_str = ", ".join(insert_columns)
        placeholders = ", ".join(["%s"] * len(insert_columns))  # for MySQL, change if needed
    
        # Build ON DUPLICATE KEY UPDATE part for MySQL
        if self.driver.lower().startswith("mysql"):
            update_str = ", ".join([f"{col}=VALUES({col})" for col in update_columns])
            sql = f"INSERT INTO {schema}.{table} ({cols_str}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {update_str};"
            # executemany for multiple rows
            con = self.engine.raw_connection()
            cursor = con.cursor()
            try:
                cursor.executemany(sql, insert_values)
                con.commit()
            except Exception as e:
                con.rollback()
                raise e
            finally:
                cursor.close()
            return "Upsert complete (MySQL)"
    
        # For PostgreSQL
        elif self.driver.lower().startswith("postgresql"):
            conflict_cols_str = ", ".join(conflict_columns)
            update_str = ", ".join([f"{col}=EXCLUDED.{col}" for col in update_columns])
            placeholders = ", ".join(["%s"] * len(insert_columns))
            sql = f"""
                INSERT INTO {schema}.{table} ({cols_str}) VALUES ({placeholders})
                ON CONFLICT ({conflict_cols_str}) DO UPDATE SET {update_str};
            """
            con = self.engine.raw_connection()
            cursor = con.cursor()
            try:
                cursor.executemany(sql, insert_values)
                con.commit()
            except Exception as e:
                con.rollback()
                raise e
            finally:
                cursor.close()
            return "Upsert complete (PostgreSQL)"
    
        else:
            raise NotImplementedError(f"Upsert not implemented for driver {self.driver}")


    @connection
    def save(self, **kwargs):
        
        connection = kwargs.get("connection")
        schema = kwargs.get("schema", None)
        table = kwargs.get("table")
        insert_columns = kwargs.get("insert_columns")
        insert_values = kwargs.get("insert_values")
        conflict_columns = kwargs.get("conflict_columns")
        update_columns = kwargs.get("update_columns")
    
        if not all([table, insert_columns, insert_values, conflict_columns, update_columns]):
            raise ValueError("Missing required parameters for save")
    
        full_table_name = f"{schema}.{table}" if schema else table
        cols_str = ", ".join(insert_columns)
        placeholders = ", ".join(["%s"] * len(insert_columns))
        
        if self.driver.lower().startswith("mysql"):
            update_str = ", ".join([f"{col}=VALUES({col})" for col in update_columns])
            sql = f"INSERT INTO {full_table_name} ({cols_str}) VALUES ({placeholders}) ON DUPLICATE KEY UPDATE {update_str};"
    
        elif self.driver.lower().startswith("postgresql"):
            conflict_cols_str = ", ".join(conflict_columns)
            update_str = ", ".join([f"{col}=EXCLUDED.{col}" for col in update_columns])
            sql = f"""
                INSERT INTO {full_table_name} ({cols_str}) VALUES ({placeholders})
                ON CONFLICT ({conflict_cols_str}) DO UPDATE SET {update_str};
            """
            print(sql)
    
        else:
            raise NotImplementedError(f"Save not implemented for driver {self.driver}")
    
        con = self.engine.raw_connection()
        cursor = con.cursor()
        try:
            cursor.executemany(sql, insert_values)
            con.commit()
            print(f"[✔] Save (upsert) completed for table {full_table_name}")
        except Exception as e:
            con.rollback()
            print(f"[✘] Save (upsert) failed for table {full_table_name} with error: {e}")
            raise
        finally:
            cursor.close()
        return "Save completed"

    @connection
    def exists(self, **kwargs):
        connection = kwargs.get("connection")
        schema = kwargs.get("schema", None)
        table = kwargs.get("table")
        column_name = kwargs.get("column_name")
        value = kwargs.get("value")
        if not table or not column_name or value is None:
            raise ValueError("Missing required parameters: table, column_name, and value")
        full_table_name = f"{schema}.{table}" if schema else table
        sql = text(f"SELECT EXISTS (SELECT 1 FROM {full_table_name} WHERE {column_name} = :val)")
        result = connection.execute(sql, {"val": value}).scalar()
        return bool(result)
		
# ----------------------------------------------------------
	
db = Database()

# ----------------------------------------------------------
# db.save(
#     schema="pextract",
#     table="studyinformation",
#     insert_columns=["uid", "pdf_filename"],
#     insert_values=[ ("80392740-5f5d-4581-9050-0be5409734bf", "amgen_NCT01327612.pdf"),
#     ],
#     conflict_columns=["uid"],
#     update_columns=["pdf_filename"]
# )

# ----------------------------------------------------------
# exists = db.exists(
#     schema='pextract',
#     table='studyinformation',
#     column_name='uid',
#     value='80392740-5f5d-4581-9050-0be5409734bf'
# )
# print("Exists?", exists)