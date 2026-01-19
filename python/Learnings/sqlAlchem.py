from sqlalchemy import create_engine,Column,Integer,String
from sqlalchemy.orm import declarative_base,sessionmaker
from faker import Faker
from random import randint
url = "sqlite:///database.db"
engine = create_engine(url=url)

Base = declarative_base()



class User(Base):
    __tablename__ = "users"

    id = Column(Integer,primary_key=True)
    name = Column(String)
    age = Column(Integer)

    def __repr__(self):
        return f"| id: {self.id:<10} | name: {self.name:<10} | age: {self.age:<10} |"
class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer,primary_key=True)
    name = Column(String)
    age = Column(Integer)
    email = Column(String)
    aadharNumber = Column(Integer)

    def __repr__(self):
        return f"| {self.id:<3} | {self.name:<20} | {self.age:<3} | {self.email:<35} | {self.aadharNumber:<20} |"

 
Base.metadata.create_all(engine)

Session = sessionmaker(engine)

session = Session()

# users = [User(id=1,name="Kartik",age=18),User(id=2,name="Prassan",age=23),User(id=3,name="Amit",age=18),]

# session.add_all(users)
# session.commit()

fake = Faker()
def add_employees(n):
    for i in range(n):
        id = int(str(i+1).zfill(3))
        em = Employee(id=id,name=fake.name(),age=randint(14,30),email=fake.email(),aadharNumber=fake.credit_card_number())

        session.add(em)
        session.commit()

def get_employees(n):
    result =  session.query(Employee).limit(n)

    print(f"+{"-"*(2+3):<3}+{"-"*(2+20):<20}+{"-"*(2+3):<3}+{"-"*(2+35):<35}+{"-"*(2+20):<20}+")
    print(f"| {"ID":<3} | {"Name":<20} | {"Age":<3} | {"Email":<35} | {"AadharNumber":<20} |")
    print(f"+{"-"*(2+3):<3}+{"-"*(2+20):<20}+{"-"*(2+3):<3}+{"-"*(2+35):<35}+{"-"*(2+20):<20}+")
    for e in result:
        print(e)
    print(f"+{"-"*(2+3):<3}+{"-"*(2+20):<20}+{"-"*(2+3):<3}+{"-"*(2+35):<35}+{"-"*(2+20):<20}+")


# add_employees(100)

get_employees(10)