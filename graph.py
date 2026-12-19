from data_structures import LinkedList, LinkedQueue, LinkedStack


class City:
    def __init__ (self,name,x=0,y=0):
        self.name=name
        self.x=x
        self.y=y
        self.neighbors=LinkedList()

class CityGraph:
    def __init__(self):
        self.cities=[]
    
    def get_city(self,city_name):
        for i in range(len(self.cities)):
            if self.cities[i].name==city_name:
                return i
        return -1
    def add_city(self,name:str,x=0,y=0):
        name=name.strip()
        if len(name)==0:
            raise ValueError('The name is not valid')
        if self.get_city(name)!=-1 :
            raise ValueError(f'The name {name} is already there')
        new_city=City(name,x,y)
        self.cities.append(new_city)
        return(len(self.cities)-1)


    def add_route(self,city1,city2,km):
        a=self.get_city(city1)
        b=self.get_city(city2)
        if a==-1 or b==-1 :
            raise ValueError('Unknown City')
        if a==b:
            raise ValueError('Can not connect between the same city')
        if km<=0 :
            raise ValueError('Invalid distance')
        if self.cities[a].neighbors.find(b) is not None:
            raise ValueError('Duplicate road')
        self.cities[a].neighbors.insert_back(b,km)
        self.cities[b].neighbors.insert_back(a,km)



    def show_graph(self):
        if len(self.cities)==0:
            print('The map is empty')
            return
        for i in range(len(self.cities)):
            city=self.cities[i]
            roads=[]
            curr=city.neighbors.head
            while curr:
                roads.append(f"{self.cities[curr.data].name} ({curr.weight} km)")
                curr=curr.next
            if len(roads)==0:
                print(f"{city.name} -> (no roads)")
            else:
                print(f"{city.name} -> "+", ".join(roads))

    def remove_route(self,city1,city2):
        a=self.get_city(city1)
        b=self.get_city(city2)
        if a==-1 or b==-1 :
            raise ValueError('Unknown City')
        if self.cities[a].neighbors.find(b) is None:
            raise ValueError('Road does not exist')
        self.cities[a].neighbors.delete(b)
        self.cities[b].neighbors.delete(a)

    def _build_path(self,parent,goal):
        path=[]
        city=goal
        while city!=-1:
            path.append(city)
            city=parent[city]
        path.reverse()
        return path

    def bfs(self,start_name,goal_name):
        start=self.get_city(start_name)
        goal=self.get_city(goal_name)
        if start==-1 or goal==-1:
            raise ValueError('Unknown City')
        if start==goal:
            return [start]

        visited=[False]*len(self.cities)
        parent=[-1]*len(self.cities)
        queue=LinkedQueue()
        queue.enqueue(start)
        visited[start]=True

        while not queue.is_empty():
            current=queue.dequeue()
            curr=self.cities[current].neighbors.head
            while curr:
                nxt=curr.data
                if not visited[nxt]:
                    visited[nxt]=True
                    parent[nxt]=current
                    if nxt==goal:
                        return self._build_path(parent,goal)
                    queue.enqueue(nxt)
                curr=curr.next
        return []

    def dfs(self,start_name,goal_name):
        start=self.get_city(start_name)
        goal=self.get_city(goal_name)
        if start==-1 or goal==-1:
            raise ValueError('Unknown City')
        if start==goal:
            return [start]

        visited=[False]*len(self.cities)
        parent=[-1]*len(self.cities)
        stack=LinkedStack()
        stack.push(start)

        while not stack.is_empty():
            current=stack.pop()
            if visited[current]:
                continue
            visited[current]=True
            if current==goal:
                return self._build_path(parent,goal)
            curr=self.cities[current].neighbors.head
            while curr:
                nxt=curr.data
                if not visited[nxt]:
                    parent[nxt]=current
                    stack.push(nxt)
                curr=curr.next
        return []

    def path_distance(self,path):
        total=0
        for i in range(len(path)-1):
            road=self.cities[path[i]].neighbors.find(path[i+1])
            if road is None:
                raise ValueError('Not a valid path')
            total+=road.weight
        return total



            