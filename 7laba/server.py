import grpc
from concurrent import futures
import sys
sys.path.append('.')  

import proto.service_pb2 as items_pb2
import proto.service_pb2_grpc as items_pb2_grpc

FAKE_DB = {
    1: {"name": "Laptop", "sku": "LAP-123"},
    2: {"name": "Mouse", "sku": "MOU-456"},
    3: {"name": "Keyboard", "sku": "KEY-789"},
}
next_id = 4

class ItemsServiceServicer(items_pb2_grpc.ItemsServiceServicer):
    
    def GetItem(self, request, context):
        item_id = request.id
        
        if item_id not in FAKE_DB:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Item with id {item_id} not found")
            return items_pb2.Item()
        
        data = FAKE_DB[item_id]
        return items_pb2.Item(
            id=item_id,
            name=data["name"],
            sku=data["sku"]
        )
    
    def CreateItem(self, request, context):
        global next_id
        
        new_id = next_id
        next_id += 1
        
        FAKE_DB[new_id] = {
            "name": request.name,
            "sku": request.sku
        }
        
        return items_pb2.Item(
            id=new_id,
            name=request.name,
            sku=request.sku
        )

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    items_pb2_grpc.add_ItemsServiceServicer_to_server(
        ItemsServiceServicer(), server
    )
    
    server.add_insecure_port('[::]:50051')
    print("gRPC сервер запущен на порту 50051...")
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()