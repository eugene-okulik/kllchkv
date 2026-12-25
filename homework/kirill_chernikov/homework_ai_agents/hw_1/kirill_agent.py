"""
Создайте своего агента, такого же,
как был на задании и добавьте ему возможность поиска файлов на компе
"""
import json

from openai import OpenAI
import os

BASE_PATH = os.path.dirname(__file__)
ROOT_FOR_LLM = os.path.dirname(os.path.dirname(BASE_PATH))

TOKEN = os.environ['TOKEN']
MODEL = 'deepseek/deepseek-v4.1-flash-1214'
URL = 'https://openrouter.ai/api/v1'

client = OpenAI(api_key=TOKEN, base_url=URL)
context = []

tools = [
    {
        'type': 'function',
        'function': {
            'name': 'read_file',
            'description': 'Function to read a file',
            'parameters': {
                'type': 'object',
                'properties': {'path': {'type': 'string', 'description': 'Path to file'}},
                'required': ['path']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'write_file',
            'description': 'Function to write to a file',
            'parameters': {
                'type': 'object',
                'properties': {
                    'path': {'type': 'string', 'description': 'Path to file'},
                    'content': {'type': 'string', 'description': 'Content to write to file'}
                },
                'required': ['path', 'content']
            }
        }
    },
    {
        'type': 'function',
        'function': {
            'name': 'search_file',
            'description': 'Function to find a file',
            'parameters': {
                'type': 'object',
                'properties': {
                    'name': {'type': 'string', 'description': 'Supposed file name'},
                },
                'required': ['file_name']
            }
        }
    }
]


def read_file(path):
    with open(path) as f:
        return f.read()


def write_file(path, content):
    with open(path, 'w') as f:
        f.write(content)
    return f'Wrote to file {path} successfully. Overall added length: {len(content)} symbols'


def search_file(name) -> list:
    """
    ищет файлы в указанном скоупе директорий
    принимает файлы без расширения - ищет по совпадению букв
    """
    dir_data = os.walk(ROOT_FOR_LLM)  # собирает список всех директорий и файлов по указанному пути сверху вниз
    paths_to_files = []

    for dir_items in dir_data:
        # dir_items = кортеж, который содержит путь к директории и файлы, которые там находятся:
        # ('/Users/k.chernikoveapteka.ru/Desktop/kllchkv/homework/kirill_chernikov/homework_7',
        # [], ['task_1.py', 'task_3.py', 'task_2.py'])

        for file_name in dir_items[2]:
            if name in file_name:
                path_to_required_file = dir_items[0]
                file_path = os.path.join(path_to_required_file, file_name)

                if file_path not in paths_to_files:
                    paths_to_files.append(file_path)

    return paths_to_files


def call_llm(messages):
    return client.chat.completions.create(
        messages=messages, model=MODEL, tools=tools
    )


while True:
    question = input('Enter your question: ')
    context.append({'role': 'user', 'content': question})

    model_response = call_llm(context)
    message = model_response.choices[0].message
    model_answer = message.content

    if model_answer:
        context.append({'role': 'assistant', 'content': model_answer})
        print(model_answer)

    tool_calls = message.tool_calls

    if tool_calls:
        tool = tool_calls[0]
        first_llm_function = tool.function

        context.append({'role': 'assistant',
                        'content': f'Function to call: {first_llm_function.name}. '
                                   f'Function arguments: {first_llm_function.arguments}'}
                       )
        function_args = json.loads(first_llm_function.arguments)

        result_tool = ''
        if first_llm_function.name:
            match first_llm_function.name:
                case 'read_file':
                    result_tool = read_file(function_args['path'])
                case 'write_file':
                    result_tool = write_file(function_args['path'], function_args['content'])
                case 'search_file':
                    result_tool = search_file(function_args['file_name'])

            # у меня result_tool для search_file = list,
            # что приводит к openai.BadRequestError: Error code: 400 - "messages[7].content[0]" must be an object
            # поэтому делаю dump
            context.append({'role': 'tool', 'content': json.dumps(result_tool), 'id': tool.id})
