import asyncio

async def task(id , td):
    print(f"executing for the id {id}")
    await asyncio.sleep(td)
    return {"id":id , "data":f"sample data for {id}"}


async def main():
    print("this is  a coroutine")
    result = await asyncio.gather(task(1 , 2) , task(2,2) , task(3,3)) #dosent handle errors
    for res in result:
        print(f"recieved result is:{res}")

asyncio.run(main())
  