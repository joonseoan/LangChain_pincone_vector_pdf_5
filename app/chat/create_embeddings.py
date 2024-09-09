from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from app.chat.vector_stores.pinecone import vector_store

def create_embeddings_for_pdf(pdf_id: str, pdf_path: str):
    print('pdf_id: ', pdf_id)  # pdf_id:  1ed8dbd7-0f29-4536-892b-551da8fbf512
    print('pdf_path: ', pdf_path)  # pdf_path:  /tmp/tmpnhmd2up3/1ed8dbd7-0f29-4536-892b-551da8fbf512

    """
    Generate and store embeddings for the given pdf

    1. Extract text from the specified PDF.
    2. Divide the extracted text into manageable chunks.
    3. Generate an embedding for each chunk.
    4. Persist the generated embeddings.

    :param pdf_id: The unique identifier for the PDF.
    :param pdf_path: The file path to the PDF.

    Example Usage:

    create_embeddings_for_pdf('123456', '/path/to/pdf')
    """

    # text splitter into manageable chunks (It is like CharacterTextSplitter)
    text_splitter = RecursiveCharacterTextSplitter(
        # 500 characters at a time for a 'Document'
        chunk_size=500,
        # 100 character overlap between each chunk of text 
        chunk_overlap=100,
    )

    # will pass an argument for the path of the PDF file on our hard drive.
    loader = PyPDFLoader(pdf_path)
    docs = loader.load_and_split(text_splitter)

    """
        For example `docs`
        [
            .
            .
            .

            Document(
                page_content='no effect, but some spices, particularly pepper, are often eaten raw and present at table for
                    conve nient use.\nShipments from Mexico and India, a major produc er, were the most frequently
                    contaminated.[27] Food\nirradiation is said to minimise this risk.[28][29]\nProduction\nStandardization',
                metadata={'source': '/tmp/tmpinix2nkx/43826015-4589-465c-8cbc-b2050b487e74', 'page': 5})
            
        ]

        `docs` is a list that consists of Document that is chunked above.
    """
    

    print(docs)
    
    
    # =================== After creating Embeddings and Pinecone Database in Chat ==========================


    # Adding docs to the vector_store with embeddings
    # It is similar with Chroma. When we have docs, we pass in this list of Documents into vector_store (Pinecone)
    # Then this vector_store is gonna use the embeddings object we created for it.
    vector_store.add_documents(docs)

