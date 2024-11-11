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

    # Re organizing `docs` to handle multiple pdf file.
    # we do not need to handle `source` which is harddisk location which is meaning less
    for doc in docs:
        doc.metadata = {
            "page": doc.metadata["page"],
            "text": doc.page_content,
            # Add `pdf_id` from PDF generator to recognize each pdf file (when they are multiple files) we upload.
            # Now go to pinecone website, and we can find the `pdf_id` there for the new vector.
            # Then we can do similarity search from user input for each pdf file.
            "pdf_id": pdf_id,
        }
    

    print(docs)
    
    
    # =================== After creating Embeddings and Pinecone Database in Chat ==========================


    # Adding docs to the vector_store with embeddings
    # It is similar with Chroma. When we have docs, we pass in this list of Documents into vector_store (Pinecone)
    # Then this vector_store is gonna use the embeddings object we created for it.

    # Upload the pdf file again. and then go to pinecone docs. Click `Docs` and then find the pinecone console.
    # Same thing in print(docs) but we can find additional attribute `source` in each record. The source is like path above
    # but it is temporary space that is not required now.

    # The issue is that the uploading stops at the point of 80% for a while and then loading again.
    # The reason is that we are adding that list of `Document` above into our vector store.
    # And again, whenever we add in documents, we first need to take each individual document, generate embeddings
    # and get the embeddings back from the OpenAPI. That embedding generating process takes a little bit of time.
    # Right now adding this file into the vector store generates 35 embeddings. (We can't adust this embedding generating time)
   
    # Python Server takes a job (uploading file and generating embeddings)
    # Then `Message Broker`, Redis will organize the jobs (in real world, there are many multiples jobs are coming in)
    # in order and send the jobs to `Workers` which is Celery here.

    # We are going to use a lib `Celery` to manage everything about our jobs from python server to worker.

    """
        1. Python server (interfacing with Celery) ---->

        The `server` is going to create a little object referred to as a job (We could think of a job as being a little bit of JSON) that
        describes some process that we need to run. For instance, `please generate embeddings and store them in our vector store for the pdf file`
        
        2. job ----> 
        
        The `message broker`, is usually something that we are not going to build it by ourselves. Usually we are going to use, not build.
        We will use Redis. This message will take the job and then send it over to `Worker`
        
        3. Message Broker, Redis  ----> 
        
        The worker is a separate python program we are going to run. As soon as job shows up,
        the worker brings an action that reads the job and says, `Oh ok. I need to find the files, spice.pdf`.
        The worker is going to execute the job.

        4. (interfacing with Celery) Worker

        [Summary]
        By using worker, rather than to generate all the embeddings immediately, we are going to instead receive the file
        as an upload, and then we are going to queue up a uploading job, and in the meantime,
        send that over to the worker, and the tell the worker that needs to generate all those embedding.
    """

    """
        After installing redis,
        Use 3 terminals:
        1. one for the server: inv dev
        2. another one for reds: redis-server
        3. the other one for worker: inv devworker

        go to web -> views -> pdf.views.py and find `def upload_file(file_id, file_path, file_name):`
        we need to modify `process_document(pdf.id)`.
    """
    

    # uploading the file to pinecone
    vector_store.add_documents(docs)

