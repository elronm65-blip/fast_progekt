from fastapi import FastAPI , HTTPException ,Request
from pydantic import BaseModel

app = FastAPI()

tickets = []
next_id = 1
class Ticket(BaseModel):
    
    customer_name:str
    title:str
    description: str
    priority: str

class  Status(BaseModel):
    status:str


@app.middleware("http")
async def log_request(request:Request , call_next):
    response = await call_next(request)
    print(f'{request.method} , {request.url.path} -> {response.status_code}')
    return response

@app.post("/tickets" , status_code=201)
def add_ticket(ticket:Ticket ):
    global next_id
    if ticket.priority not in ["LOW", "MEDIUM", "HIGH"]:
        raise HTTPException(status_code =422 ,detail="Priority must be LOW, MEDIUM, or HIGH")
    if len(ticket.customer_name.strip()) == 0 or len(ticket.title.strip())== 0 :
        raise HTTPException(status_code = 422 ,detail = "Description must be at least 5 characters")
    if len(ticket.description) < 5:
        raise HTTPException(status_code=422, detail="Description must be at least 5 characters")
    new_ticket = {
        "id": next_id,
        "customer_name": ticket.customer_name,
        "title": ticket.title,
        "description": ticket.description,
        "priority": ticket.priority,
        "status": "OPEN"
    }

    next_id += 1
    tickets.append(new_ticket)
    return new_ticket

def calculate_summary(tickets):
    total =0
    open_count =0
    closed =0
    in_progress =0
    high_priority_active =0
    for t in tickets:
        total +=1
        if t["status"] =="OPEN":
            open_count += 1
        elif t["status"] == "CLOSED":
            closed +=1
        elif t["status"] =="IN_PROGRESS":
            in_progress +=1    
        if  t["status"]  in["OPEN","IN_PROGRESS"] and t["priority"] =="HIGH":
            high_priority_active += 1
    dic ={"total":total ,"open":open_count,"closed":closed,"in_progress":in_progress,"high_priority_active":high_priority_active}
    return dic
@app.get("/tickets/summary")
def all_tickets_show():
    return calculate_summary(tickets)

@app.get("/tickets")
def show_tickets(priority:str=None , status:str =None):
    result = []
    for t in tickets:
        if priority  is not None and t["priority"] != priority:
            continue
        if status is not None and t["status"] != status:
            continue
        result.append(t)
    return result    

def find_id(ticket_id):
    for t in tickets:
        if t["id"]==ticket_id:
            return t
    raise HTTPException(status_code = 404 ,detail= "Ticket not found")    
     
    
@app.get("/tickets/{ticket_id}")
def  search_by_id(ticket_id:int):
    return  find_id(ticket_id)

@app.patch("/tickets/{ticket_id}/status")
def update_status(ticket_id:int ,  new_status:Status):
    ticket  = find_id(ticket_id)
    if new_status.status not in ["CLOSED" ,"OPEN" , "IN_PROGRESS"]:
        raise HTTPException(status_code =422 ,detail ="staatus code is not exxiting")
    if ticket["status"] == "CLOSED":
        raise HTTPException(status_code =409 ,detail ="staatus code is close cannot change")
    if ticket["status"] =="IN_PROGRESS" and  new_status.status == "OPEN":
        raise  HTTPException(status_code =409 ,detail ="progress canot be change to open")
    if ticket["status"] ==  new_status.status:
        raise  HTTPException(status_code =409,detail ="Ticket is already in this status")
    ticket["status"] = new_status.status
    return ticket
    


@app.delete("/tickets/{ticket_id}", status_code =204)  
def delete(ticket_id:int):
    for_delete = find_id(ticket_id)
    if for_delete["status"] in ["OPEN" , "IN_PROGRESS"]:
        raise HTTPException(status_code = 409 ,detail ="canot delete open tickets")
    
    tickets.remove(for_delete)
    return 
         

        
    
