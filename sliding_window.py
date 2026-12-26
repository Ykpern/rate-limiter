"""Sliding-window admission control with rejection and retry timing."""

from collections import defaultdict,deque

class SlidingWindow:
    def __init__(self,capacity,rate):
        if capacity<=0 or rate<=0: raise ValueError("Invalid limits")
        self.capacity=capacity
        self.width=capacity/rate
        self.clients=defaultdict(deque)
    def request(self,client,now):
        queue=self.clients[client]
        if queue and now<queue[-1]: raise ValueError("Non-monotonic clock")
        while queue and now-queue[0]>=self.width: queue.popleft()
        if len(queue)>=self.capacity: return False,max(0,self.width-(now-queue[0]))
        queue.append(now)
        return True,0

def analyze(data):
    model=SlidingWindow(data["capacity"],data["rate"])
    rows=[]
    for request in data["requests"]:
        approved,retry=model.request(request["client"],request["time"])
        rows.append({"client":request["client"],"allowed":approved,"retry_after":retry})
    return {"requests":rows,"rejected":sum(not x["allowed"] for x in rows)}
