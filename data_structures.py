class Node:
    def __init__ (self,data,weight=None):
        self.data=data
        self.weight=weight
        self.next=None

class LinkedList:
    def __init__(self):
        
        self.head=None
        self.tail=None

    def is_empty(self):
        return self.head is None

    def insert_front(self,data,weight=None):
        new_node=Node(data,weight)
        if self.is_empty():
            self.head=new_node
            self.tail=new_node
            return 
        
        new_node.next=self.head
        self.head=new_node
    
    def insert_back(self,data,weight=None):
        new_node=Node(data,weight)
        if self.is_empty():
            self.head=new_node
            self.tail=new_node
            return 
        
        self.tail.next=new_node
        self.tail=new_node

    def display_linkedList(self):
        curr=self.head
        while curr:
            print(curr.data,end='->')
            curr=curr.next
        print(None)


    def find(self,target):
        curr=self.head
        while curr:
            if curr.data==target:
                return curr
            curr=curr.next
        return None

    def delete(self,target):
        prev=None
        curr=self.head
        while curr:
            if curr.data==target:
                if prev is None:
                    self.head=curr.next
                else:
                    prev.next=curr.next
                if curr is self.tail:
                    self.tail=prev
                return True
            prev=curr
            curr=curr.next
        return False
         
        


class LinkedStack:
    def __init__(self):
        self.top = None 
        self._size = 0
    def is_empty(self):
        return self.top is None
    def size(self):
        return self._size
    def push(self, x):
        node = Node(x)
        node.next = self.top 
        self.top = node 
        self._size += 1

    def pop(self):
        if self.is_empty():
            raise IndexError("Stack Underflow")
        x = self.top.data
        self.top = self.top.next 
        self._size-= 1
        return x
    def peek(self):
        if self.is_empty():
            raise IndexError("Stack is empty")
        return self.top.data



class LinkedQueue:
    def __init__(self):
        self.front=None 
        self.rear=None
        self._size=0
    
    def enqueue(self,item):
        new_node=Node(item) 
        if self.rear is None: 
            self.front= new_node 
            self.rear=new_node
        else: 
            self.rear.next=new_node 
            self.rear=new_node 
        self._size+=1

    def dequeue(self):
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        value=self.front.data 
        self.front=self.front.next 
        if self.front is None: 
            self.rear=None
        self._size-=1
        return value

    def is_empty(self):
        return self.front is None
    def peek(self):
        if self.is_empty():
            raise IndexError("peek from empty queue")
        return self.front.data
