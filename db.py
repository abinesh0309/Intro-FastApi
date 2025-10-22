import sqlite3
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel

app= FastAPI()

con=sqlite3.connect("test.db",check_same_thread=False)
cursore=con.cursor()
# cursore.execute('''
#             create table if not exists items(
#                 item_id integer primary key autoincrement,
#                 name text not null,
#                 des text 
#             )
#            ''')
# con.commit()

class item(BaseModel):
    name :str
    des : str

@app.post("/items/create")
def create_item(i:item):
    try:
        cursore.execute("insert into items(name,des) values(?,?)",(i.name,i.des))
        con.commit()
        return {"msg":"item stores success.."}
    
    except Exception as e:
        return HTTPException(status_code=400,detail=f"unable to store {e}")
    
    