import grpc
import proto.service_pb2 as items_pb2
import proto.service_pb2_grpc as items_pb2_grpc

def test_get_item():
    channel = grpc.insecure_channel('localhost:50051')
    stub = items_pb2_grpc.ItemsServiceStub(channel)
    
    response = stub.GetItem(items_pb2.GetItemRequest(id=1))
    print(f"GetItem(1): id={response.id}, name={response.name}, sku={response.sku}")
    
    response = stub.CreateItem(items_pb2.CreateItemRequest(
        name="Tablet", sku="TAB-001"
    ))
    print(f"CreateItem: id={response.id}, name={response.name}, sku={response.sku}")

if __name__ == '__main__':
    test_get_item()