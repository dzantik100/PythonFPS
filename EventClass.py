

class Event:
    def __init__(self):
        self.functions=[]
        pass



    def Connect(self,function):
        self.functions.append(function)
            
        return function
  
    def DisConnect(self,function):
        if function in self.functions:
            self.functions.remove(function)

    def Fire(self,*args):
        for i in self.functions:
            i(*args)
        pass


AimEvent=Event()


CrouchEvent=Event()

FallEvent=Event()
