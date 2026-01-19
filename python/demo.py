

class TodoItem:
    id = "32"
    title = "Demo title"

    def __repr__(self):
        return f"todo(id='{self.id}',title='{self.title}')"
    

t1 = TodoItem(id="343",title="deee")

print(t1)


