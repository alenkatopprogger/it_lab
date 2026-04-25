
import requests
import json
from typing import Dict, Any, Optional

PROJECT_CODE = "items-s05"
GRAPHQL_URL = "http://localhost:8121/graphql"


def build_payload(query: str, variables: dict) -> dict:
    return {
        "query": query,
        "variables": variables
    }


def execute_graphql(query: str, variables: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    if variables is None:
        variables = {}
    
    payload = build_payload(query, variables)
    
    try:
        response = requests.post(GRAPHQL_URL, json=payload)
        response.raise_for_status()
        result = response.json()
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"Ошибка HTTP запроса: {e}")
        return {"errors": [{"message": str(e)}]}
    except json.JSONDecodeError as e:
        print(f"Ошибка парсинга JSON ответа: {e}")
        return {"errors": [{"message": "Invalid JSON response"}]}


def handle_response(response: Dict[str, Any]) -> None:
    if "errors" in response and response["errors"]:
        print("Ошибки GraphQL:")
        for error in response["errors"]:
            print(f"  - {error.get('message', 'Unknown error')}")
            if "locations" in error:
                print(f"    Location: {error['locations']}")
            if "path" in error:
                print(f"    Path: {error['path']}")
    
    if "data" in response:
        print("Данные получены:")
        print(json.dumps(response["data"], indent=2, ensure_ascii=False))
    
    if not response.get("data") and not response.get("errors"):
        print("Пустой ответ от сервера")


def query_items(item_id: Optional[int] = None) -> None:
    print("\n" + "="*50)
    print(" Выполнение QUERY запроса")
    print("="*50)
    
    if item_id:
        query = """
        query GetItem($id: ID!) {
            item(id: $id) {
                id
                name
                sku
                createdAt
                updatedAt
            }
        }
        """
        variables = {"id": str(item_id)}
    else:
        query = """
        query GetAllItems {
            items {
                id
                name
                sku
                createdAt
                updatedAt
            }
        }
        """
        variables = {}
    
    response = execute_graphql(query, variables)
    handle_response(response)


def create_item(name: str, sku: str) -> None:
    print("\n" + "="*50)
    print("Выполнение MUTATION запроса")
    print("="*50)
    
    mutation = """
    mutation CreateItem($name: String!, $sku: String!) {
        createItem(input: {
            name: $name,
            sku: $sku
        }) {
            id
            name
            sku
            createdAt
            updatedAt
        }
    }
    """
    
    variables = {
        "name": name,
        "sku": sku
    }
    
    print(f"Создание элемента: name='{name}', sku='{sku}'")
    response = execute_graphql(mutation, variables)
    handle_response(response)


def main():
    print("🚀 GraphQL Клиент для Items Service")
    print(f"📦 Проект: {PROJECT_CODE}")
    print(f"🔗 Endpoint: {GRAPHQL_URL}")
    
    try:
        query_items()
        create_item(
            name="Тестовый товар",
            sku=f"TEST-{PROJECT_CODE}-001"
        )
        
    except KeyboardInterrupt:
        print("\n\n👋 Клиент остановлен пользователем")
    except Exception as e:
        print(f"\n💥 Непредвиденная ошибка: {e}")


if __name__ == "__main__":
    main()