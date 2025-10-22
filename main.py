from fastapi import FastAPI,Query,Path,Form,File,UploadFile,HTTPException,Cookie,Response
from pydantic import BaseModel,Field
from typing import Optional,List
import pandas as pd
from PyPDF2 import PdfReader
import io
import uuid
from datetime import datetime,timedelta

emp=[
    {'name':'abi',
     'id': 1,
     'place': 'chennai'},
     {'name':'abi',
     'id': 2,
     'place': 'chennai'}
]
class manf(BaseModel):
   company : str
   country : str


class items(BaseModel):
   name : str = Field(min_length=3, max_length=8,pattern="^[a-zA-Z]")
   price : float = Field(gt=0,lt=1000)
   availability : Optional [bool] = None
   manufacturer : manf

couname="admin"
copass="1234"

session={}
time=10

app=FastAPI()

@app.get("/display/{id}") #path parameter
def view(id):
    return f"id : {id}"

@app.get("/display1/{id}") 
def view(id:int):
  for e in emp:
     if e['id']==id:
        return e

#query parameter and validation
@app.get("/display2")
def viewq(id : int = Query(ge=100,le=200)):
   for e in emp:
      if e['id']==id:
         return e
      
@app.get("/dis")
def viewq(id : int = Query(ge=100,le=200),
          name: str = Query(min_length=3, max_length=8,regex="^[A-Za-z]")):
   for e in emp:
      if e['id']==id and e['name'].lower== name.lower :
         return e
   
#request body
# used to send structured data to server
@app.post("/dispaly3/")
def viewp(data : items):
   return {"msg":"item Recived ","data":data}

#pydantic model
# validation ,serialization, documentation

#path parameter in validation

@app.get("/dis1/{id}")
def viewq(id : int = Path(ge=100,le=200),
          name: str = Path(min_length=3, max_length=8,regex="^[A-Za-z]")):
   for e in emp:
      if e['id']==id and e['name'].lower== name.lower :
         return e
      
@app.post("/feed")
def nantha(name :str = Form(...),
            email: str = Form(...)
            ): 
   return{
      "status":"Feedback recived",
      "name": name
   }
  
#file upload
@app.post("/file-upload/")
async def file_upload(file : UploadFile=File(...)):
   content = await file.read()

   try:
      text_p=content.decode("utf-8")[:200]
   except UnicodeDecodeError:
      text_p="can't be viewd"

   return{
      "File Name":file.filename,
      "contenttype": file.content_type,
      "filesize":len(content),
      "text":text_p
   }

#multiple files
@app.post("/read-files/")
async def file_upload4(files : List[UploadFile] = File(...)):

   result=[]
   for file in files:
      content = await file.read()

      try:
         text_p=content.decode("utf-8")[:200]
      except UnicodeDecodeError:
         text_p="can't be viewd"
      result.append({
      "File Name":file.filename,
      "contenttype": file.content_type,
      "filesize":len(content),
      "text":text_p
       })

   return result


#diff files
@app.post("/files/")
async def read(file : UploadFile=File(...)):
   content = await file.read()
   name = file.filename.lower()

   if name.endswith((".xls",".xlxs")):
      df=pd.read_excel(io.BytesIO(content))
      return {"type":"excel","preview":df.head(3).to_dict()}
   
   elif name.endswith((".pdf")):
      reader=PdfReader(io.BytesIO(content))
      text="".join([p.extract_text() or "" for p in reader.pages[:2]])
      return {"type":"pdf","preview":text.strip()[:500]}
   
   return {"error":"unsup file"}

@app.post("/login")
def login(uname : str , pa:str,res:Response):
   if couname==uname and copass==pa:
          sid=str(uuid.uuid4())
          cur_time=datetime.now()
          exp_time=cur_time+timedelta(seconds=time)
          print('current time:',cur_time)
          print("expire time:",exp_time)
          session[sid]={"username":uname,"expire":exp_time}
          res.set_cookie(key='sid',value=sid,httponly=True,max_age=time)
          return{"msg":"login success"}

   else:
      raise HTTPException(status_code=401,detail="invalid user")
   

@app.get("/home")
def home(sid: Optional[str]= Cookie(None)):
   if sid is None or sid not in session:
      raise HTTPException(status_code=401,detail="not auth")
   
   session_data =session[sid]
   if session_data['expire']< datetime.now():
          session.pop(sid)

   return {"data":session}

   #rate limiting 
