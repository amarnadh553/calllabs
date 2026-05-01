import os
import time
from sqlalchemy import text
from calllabs.utils.database import engine

def execute_sql_tables(sql_params: list, sql_folder_path: str):
    with engine.connect() as conn:
        for param_set in sql_params:
            file_name = param_set.pop("file_name")
            file_path = os.path.join(sql_folder_path, file_name)

            if not os.path.exists(file_path):
                print(file_path)
                print(f"File not found: {file_name}")
                continue

            with open(file_path, "r", encoding="utf-8") as sql_file:
                try:
                    raw_sql = sql_file.read()
                    formatted_sql = raw_sql.format(**param_set)

                    conn.execute(text(formatted_sql))
                    conn.commit()
                    print(f"Executed {file_name} successfully.")
                    time.sleep(1)
                except Exception as e:
                    print(f"Error in {file_name}: {e}")
                    conn.rollback()

# def execute_sql_tables(sql_params: list, sql_folder_path: str):
#     with engine.connect() as conn:
#         for param_set in sql_params:
#             file_name = param_set.get("file_name")  # ✅ don't pop
#             file_path = os.path.join(sql_folder_path, file_name)

#             if not os.path.exists(file_path):
#                 print(file_path)
#                 print(f"File not found: {file_name}")
#                 continue

#             with open(file_path, "r", encoding="utf-8") as sql_file:
#                 try:
#                     raw_sql = sql_file.read()

#                     # ✅ remove file_name before formatting
#                     format_params = {k: v for k, v in param_set.items() if k != "file_name"}

#                     formatted_sql = raw_sql.format(**format_params)

#                     conn.execute(text(formatted_sql))
#                     conn.commit()
#                     print(f"Executed {file_name} successfully.")
#                     time.sleep(1)

#                 except Exception as e:
#                     print(f"Error in {file_name}: {e}")
#                     conn.rollback()
