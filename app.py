#function lvl

from fastapi import FastAPI,Depends


#global lvl
def ver_tok(tok:str='123'):
    if tok!='123':
        raise Exception("invalid token")
    return tok
# app=FastAPI(dependencies=[Depends(ver_tok)])
app=FastAPI()

def db():
    return{"db":"connected"}

@app.get("/display")
async def dis(a:dict=Depends(db)):
    return {"msg":"this is from display","db_status":a} 

#class lvl
class User:
    def __init__(self):
         self.name="abi"
         self.age=22

def getuser():
    return User()

# @app.get("/user_data")
# async def di(a:User=Depends(getuser)):
#     return {"name":a.name,"age":a.age}



@app.get("/dis")
async def d():
    return{"msg":"hello"}

#sub lvl



