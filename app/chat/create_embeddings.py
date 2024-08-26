from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

def create_embeddings_for_pdf(pdf_id: str, pdf_path: str):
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
        # 500 characters at a time and 
        chunk_size=500,
        # 100 character overlap between each chunk of text 
        chunk_overlap=100,
    )

    # will pass an argument for the path of the PDF file on hour hard drive.
    loader = PyPDFLoader(pdf_path)
    docs = loader.load_and_split(text_splitter)

    print(docs)