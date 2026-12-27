"""Hand-written data structures used by WattWise services."""
import heapq

PRIORITY_RANK = {"critical": 0, "high": 1, "medium": 2, "low": 3}

class PriorityQueue:
    """Binary min-heap: critical first, FIFO tie-break by arrival/id."""
    def __init__(self): self._heap=[]; self._seq=0
    def push(self,item):
        heapq.heappush(self._heap,(PRIORITY_RANK.get(item["priority"],2),item.get("id",self._seq),self._seq,item)); self._seq+=1
    def pop(self):
        return heapq.heappop(self._heap)[3] if self._heap else None
    def __len__(self): return len(self._heap)

class Stack:
    def __init__(self): self.items=[]
    def push(self,x): self.items.append(x)
    def pop(self): return self.items.pop() if self.items else None

class Queue:
    def __init__(self): self.items=[]
    def enqueue(self,x): self.items.append(x)
    def dequeue(self): return self.items.pop(0) if self.items else None

def balance(appliances,capacity):
    """Greedy priority-queue scheduling within available watts."""
    pq=PriorityQueue()
    for a in appliances:
        if a.get("is_on",1): pq.push(a)
    running=[]; deferred=[]; left=float(capacity)
    while len(pq):
        a=pq.pop()
        if a["watts"]<=left:
            running.append({**a,"reason":f"{a['priority']} priority; {a['watts']} W fits in {left:g} W remaining."}); left-=a["watts"]
        else:
            deferred.append({**a,"reason":f"Needs {a['watts']} W but only {left:g} W remains."})
    return {"capacity":capacity,"remaining":left,"used":capacity-left,"running":running,"deferred":deferred}

def linear_search(values,target):
    steps=[]
    for i,v in enumerate(values):
        steps.append(i)
        if v==target: return {"found":True,"index":i,"comparisons":len(steps),"steps":steps}
    return {"found":False,"index":-1,"comparisons":len(steps),"steps":steps}

def binary_search(values,target):
    data=sorted(values); lo,hi=0,len(data)-1; steps=[]
    while lo<=hi:
        mid=(lo+hi)//2; steps.append(mid)
        if data[mid]==target: return {"found":True,"index":mid,"comparisons":len(steps),"steps":steps,"sorted":data}
        if data[mid]<target: lo=mid+1
        else: hi=mid-1
    return {"found":False,"index":-1,"comparisons":len(steps),"steps":steps,"sorted":data}
