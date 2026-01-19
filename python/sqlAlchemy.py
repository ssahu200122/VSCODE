from sqlalchemy import create_engine, Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import declarative_base, sessionmaker, relationship


engine = create_engine('sqlite:///learning.db')


Base = declarative_base()


class TodoItem(Base):
    __tablename__ = 'todos'  # Name of the table in the database

    # Here we define the columns
    id = Column(Integer, primary_key=True) # Unique ID for every task
    title = Column(String)                 # The task name
    is_completed = Column(Boolean, default=False)
    
    # Optional: A helper to print the object nicely
    def __repr__(self):
        return f"<Todo(id ='{self.id}',title='{self.title}', done={self.is_completed})>"


Base.metadata.create_all(engine)


Session = sessionmaker(bind=engine)
session = Session()

# --- A. CREATE (Add Data) ---
task1 = TodoItem(title="Learn SQLAlchemy")
task2 = TodoItem(title="Build the UI")

# Add to the "staging area"
session.add(task1)
session.add(task2)

# Commit the changes (Save to file)
session.commit() 
print("Tasks added!")


all_tasks = session.query(TodoItem).all()
# print("\nAll Tasks:", all_tasks)

for task in all_tasks:
    print(task.title)


