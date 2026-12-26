# rag.py
import os
import csv
import pandas as pd
from mock_llm import hash_embed

ARTICLES_FILE_PATH = os.path.join("data","kb_articles.csv")
articles = pd.read_csv(ARTICLES_FILE_PATH)
articles = articles[["article_id","text"]] #Drop the title column as it is not required.

QUESTIONS_FILE_PATH = os.path.join("data","kb_questions.csv")
questions = pd.read_csv(QUESTIONS_FILE_PATH) #question_id, question, gold_article_id.

embedded_article_chunks_mapped_article_id = []

def create_chunks(df_articles):
    article_chunks = []
    dict_article_id_chunk = {}

    if df_articles is None:
        print("Expected articles dataframe but none supplied. Processing stopped!")
        return article_chunks  #return an empty list.

    for article_id, txt in zip(articles['article_id'], articles['text']):
        article_chunk = f"{article_id} {txt}"
        dict_article_id_chunk["article_id"] = article_id
        dict_article_id_chunk["article_chunk"] = article_chunk
        
        article_chunks.append(dict_article_id_chunk.copy())  #Semantic chunking used.
        dict_article_id_chunk.clear()

    return article_chunks

     
def embed_article_chunks_and_questions(lst_article_chunks,question):
    
    lst_embedded_article_chunks = []
    lst_embedded_question = []
    dict_embedded_article_mapped_article_id = {}

    #Embed both article chunks and questions using hash_embed function imported from mock_llm.
    #Embed article chunks.
    for article_chnk in lst_article_chunks:
        dict_embedded_article_mapped_article_id["article_id"] = article_chnk["article_id"]
        dict_embedded_article_mapped_article_id["article_chunk_embedded"] = hash_embed(article_chnk["article_chunk"])
        lst_embedded_article_chunks.append(dict_embedded_article_mapped_article_id.copy())
        dict_embedded_article_mapped_article_id.clear()

    #Embed questions.
    lst_embedded_question.append(hash_embed(question))

    return (lst_embedded_article_chunks,lst_embedded_question)


def rank_chunks_by_similarity(embedded_article_chunks,embedded_question):
    cosine_sim = 0.0
    lst_cos_sim = []
    dict_article_cos_sim = {}
    
    # Extract the vector if it was wrapped in a list
    if isinstance(embedded_question, list):
        embedded_question = embedded_question[0]
    
    for embedded_article_chunk in embedded_article_chunks:
         cosine_sim = embedded_article_chunk["article_chunk_embedded"]@embedded_question
         dict_article_cos_sim["article_id"] = embedded_article_chunk["article_id"]
         dict_article_cos_sim["cos_sim"] = cosine_sim
         lst_cos_sim.append(dict_article_cos_sim.copy())
         dict_article_cos_sim.clear()

    # sort by 'cos_sim' in descending order.
    ranked_chunks_by_cos_sim = sorted(lst_cos_sim, key=lambda item: item["cos_sim"], reverse=True)
    return ranked_chunks_by_cos_sim

if __name__ == "__main__":
    #create article chunks
    article_chunks_created = create_chunks(articles)
    ranked_chunks_by_cosine_sim = []

    for question in questions["question"]:
        embed_article_chunks, embed_question = embed_article_chunks_and_questions(article_chunks_created,question)
        ranked_chunks_by_cosine_sim = rank_chunks_by_similarity(embed_article_chunks,embed_question)

        OUT_FILE_PATH = os.path.join("outputs","ranked_chunks_by_cosine_sim.csv")
        file_exists = os.path.exists(OUT_FILE_PATH)

        with open(OUT_FILE_PATH,"a",encoding="utf-8") as of:
            writer = csv.writer(of)
            if not file_exists:
                writer.writerow(["Question","Ranked Article Chunks By Cosine Similarity"])
            writer.writerow([question,ranked_chunks_by_cosine_sim])

    print("Article chunks ranked by cosine similarity for each question in kb_questions.csv file!")