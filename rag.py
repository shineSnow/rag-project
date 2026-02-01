from langchain_community.chat_models import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough

import config_data
from vector_store import VectorStoreService


def print_prompt(prompt):
    print("_" * 20)
    print(prompt.to_string())
    print("_" * 20)
    return prompt


class RagService:
    def __init__(self):
        self.vector_service = VectorStoreService(embedding=DashScopeEmbeddings(model=config_data.embedding_model_name))
        self.prompt_template = ChatPromptTemplate.from_messages([
            ("system", "以我提供的的资料为主，简洁专业的回答用户的问题。参考资料{context}"),
            ("user", "请回答用户的提问：{input}")
        ])
        self.chat_model = ChatTongyi(model=config_data.chat_model_name)
        self.chain = self.__get_chain()

    def __get_chain(self):
        retriever = self.vector_service.get_retriever()

        def format_document(docs: Document):
            if not docs:
                return "无相关参考资料"
            formatted_docs = ""
            for doc in docs:
                formatted_docs += f"文档片段：{doc.page_content}\n,文档元数据：{doc.metadata}\n\n"

            return formatted_docs

        chain = (
                {
                    "input": RunnablePassthrough(),
                    "context": retriever | format_document,
                } | self.prompt_template | print_prompt | self.chat_model | StrOutputParser()
        )

        return chain


if __name__ == "__main__":
    res = ragService = RagService().chain.invoke("介绍一下曹邺,附上链接")
    print(res)
