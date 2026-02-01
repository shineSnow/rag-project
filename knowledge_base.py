import hashlib
import os.path
from datetime import datetime
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

import config_data as config

def check_md5(md5_str:str):
    """经检查传入的md5字符串是否已经存储过"""
    if not os.path.exists(config.md5_path):
        open(config.md5_path, 'w').close()
        return False
    else:
        for line in open(config.md5_path, 'r',encoding='utf-8').readlines():
            line = line.strip()
            if line == md5_str:
                return True
        return False

def save_md5(md5_str:str):
    """保存传入的md5字符串到文件内"""
    with open(config.md5_path, 'w',encoding='utf-8') as f:
        f.write(md5_str + "\n")

def get_string_md5(input_str:str,encoding='utf-8'):
    """获取文件内容的md5字符串"""
    str_bytes = input_str.encode(encoding)

    md5_obj = hashlib.md5()
    md5_obj.update(str_bytes)
    return md5_obj.hexdigest()

class KnowledgeBaseService(object):

    def __init__(self):
        os.makedirs(config.persist_directory, exist_ok=True)
        self.chroma=Chroma(
            collection_name=config.collection_name,
            embedding_function=DashScopeEmbeddings(model="text-embedding-v4"),
            persist_directory=config.persist_directory,

        )  # chroma向量库
        self.spliter=RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            separators=config.separators,
            length_function=len
        )  # 文本分割对象

    def upload_by_str(self, data:str,filename):
        md5_hex = get_string_md5(data)

        if(check_md5(md5_hex)):
            return "[跳过]，内容已经存在"

        if len(data) > config.max_split_char_number:
            knowledge_chunks:list[str] = self.spliter.split_text(data)
        else:
            knowledge_chunks = [data]

        metadata={
            "source":filename,
            "create_time":datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator":"小曹"
        }

        self.chroma.add_texts(knowledge_chunks,metadatas=[metadata for _ in knowledge_chunks])
        save_md5(md5_hex)
        return "[成功]内容已经成功存入向量数据库"


if __name__ == '__main__':
    service=KnowledgeBaseService()
    r = service.upload_by_str("周结论","test.txt")
    print(r)