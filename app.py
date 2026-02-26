"""
Offline RAG Chatbot
High-Performance Document-Based AI Assistant

This chatbot provides fast, accurate answers from uploaded documents using:
- Advanced semantic search with ChromaDB
- Hybrid retrieval with re-ranking
- Optimized LLM generation with Ollama
- Continuous learning from feedback
"""

import gradio as gr
import logging
from pathlib import Path
import time
import os
from typing import List, Tuple, Optional

# Import modules
from config_loader import get_config
from modules.ingestion import PDFParser, Chunker, Embedder
from modules.storage import VectorStore, DocumentStore, FeedbackStore
from modules.retrieval import Retriever, ContextBuilder
from modules.generation import QueryHandler


# Setup logging
def setup_logging(config):
    """Setup application logging"""
    log_config = config.get_logging_config()
    log_file = log_config.get('file', 'User_Data/logs/chatbot.log')
    
    # Create logs directory
    Path(log_file).parent.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=log_config.get('level', 'INFO'),
        format=log_config.get('format', '%(asctime)s - %(name)s - %(levelname)s - %(message)s'),
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )
    
    return logging.getLogger(__name__)


class RAGChatbot:
    """Main RAG Chatbot Application"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        # Load configuration
        self.config = get_config(config_path)
        self.logger = setup_logging(self.config)
        
        self.logger.info("=" * 60)
        self.logger.info("Initializing Offline RAG Chatbot")
        self.logger.info("=" * 60)
        
        # Initialize components
        self._initialize_components()
        
        self.logger.info("Chatbot initialized successfully!")
    
    def _initialize_components(self):
        """Initialize all system components"""
        
        # Ingestion components
        self.logger.info("Initializing ingestion components...")
        ingestion_config = self.config.get_ingestion_config()
        
        self.pdf_parser = PDFParser(
            extract_images=ingestion_config['pdf'].get('extract_images', False),
            extract_tables=ingestion_config['pdf'].get('extract_tables', True)
        )
        
        self.chunker = Chunker(
            strategy=ingestion_config['chunking'].get('strategy', 'semantic'),
            chunk_size=ingestion_config['chunking'].get('chunk_size', 512),
            chunk_overlap=ingestion_config['chunking'].get('chunk_overlap', 128),
            separators=ingestion_config['chunking'].get('separators')
        )
        
        model_config = self.config.get_model_config()
        self.embedder = Embedder(
            model_name=model_config['embeddings'].get('model_name', 'all-MiniLM-L6-v2'),
            device=model_config['embeddings'].get('device', 'cpu'),
            batch_size=model_config['embeddings'].get('batch_size', 32)
        )
        
        # Warm up embedder
        self.embedder.cache_model()
        
        # Storage components
        self.logger.info("Initializing storage components...")
        vector_config = self.config.get_vector_store_config()
        
        self.vector_store = VectorStore(
            persist_directory=vector_config.get('persist_directory', 'User_Data/chroma_db'),
            collection_name=vector_config.get('collection_name', 'documents'),
            distance_metric=vector_config.get('distance_metric', 'cosine')
        )
        
        self.document_store = DocumentStore(
            db_path=self.config.get('paths.database', 'User_Data/database') + '/documents.db'
        )
        
        self.feedback_store = FeedbackStore(
            db_path=self.config.get('paths.database', 'User_Data/database') + '/feedback.db'
        )
        
        # Retrieval components
        self.logger.info("Initializing retrieval components...")
        retrieval_config = self.config.get_retrieval_config()
        
        self.retriever = Retriever(
            vector_store=self.vector_store,
            embedder=self.embedder,
            use_reranking=retrieval_config.get('reranking', {}).get('enabled', True),
            reranker_model=retrieval_config.get('reranking', {}).get('model', 'cross-encoder/ms-marco-MiniLM-L-6-v2'),
            top_k=retrieval_config.get('search', {}).get('top_k', 10),  # Increased default
            score_threshold=retrieval_config.get('search', {}).get('score_threshold', 0.3)  # Lowered from 0.7 to 0.3 for more permissive retrieval
        )
        
        self.context_builder = ContextBuilder(
            max_context_length=retrieval_config.get('context', {}).get('max_context_length', 4096),
            include_metadata=retrieval_config.get('context', {}).get('include_metadata', True),
            add_source_references=retrieval_config.get('context', {}).get('add_source_references', True)
        )
        
        # Generation components
        self.logger.info("Initializing generation components...")
        llm_config = model_config.get('llm', {})
        
        self.query_handler = QueryHandler(
            model_name=llm_config.get('model_name', 'llama3.2:latest'),
            temperature=llm_config.get('temperature', 0.3),  # Increased from 0.1 for more elaborated responses
            max_tokens=llm_config.get('max_tokens', 4096),  # Increased from 2048 for longer, detailed answers
            timeout=llm_config.get('timeout', 60)  # Increased timeout for complex queries
        )
    
    def process_document(self, file_path: str) -> Tuple[bool, str]:
        """
        Process and index a document
        
        Args:
            file_path: Path to the PDF file
            
        Returns:
            (success, message)
        """
        try:
            file_name = Path(file_path).name
            
            # Check if already exists
            if self.document_store.document_exists(file_name):
                return False, f"Document '{file_name}' already exists in the database."
            
            self.logger.info(f"Processing document: {file_name}")
            
            # Step 1: Parse PDF
            self.logger.info("Parsing PDF...")
            parsed_doc = self.pdf_parser.parse(file_path)
            
            # Step 2: Chunk document
            self.logger.info("Chunking document...")
            chunks = self.chunker.chunk_document(parsed_doc)
            
            if not chunks:
                return False, "No text content found in the document."
            
            # Step 3: Generate embeddings
            self.logger.info("Generating embeddings...")
            embedded_chunks = self.embedder.embed_chunks(chunks)
            
            # Step 4: Store in vector database
            self.logger.info("Storing in vector database...")
            self.vector_store.add_chunks(embedded_chunks)
            
            # Step 5: Store metadata
            file_size = os.path.getsize(file_path)
            doc_id = self.document_store.add_document(
                file_name=file_name,
                file_path=file_path,
                file_size=file_size,
                num_pages=parsed_doc['num_pages'],
                num_chunks=len(chunks),
                metadata=parsed_doc['metadata']
            )
            
            self.document_store.add_chunks(doc_id, chunks)
            
            self.logger.info(f"Document processed successfully: {file_name}")
            
            return True, f"✅ Successfully processed '{file_name}'\n- Pages: {parsed_doc['num_pages']}\n- Chunks: {len(chunks)}"
            
        except Exception as e:
            self.logger.error(f"Error processing document: {e}", exc_info=True)
            return False, f"❌ Error processing document: {str(e)}"
    
    def _build_enhanced_prompt(self, query: str, context: str) -> str:
        """
        Build an enhanced prompt for more elaborated, accurate, and efficient answers
        
        Args:
            query: Original user query
            context: Retrieved context from documents
            
        Returns:
            Enhanced query with instructions
        """
        enhanced_prompt = f"""Based on the provided context, answer the following question in a comprehensive and accurate manner.

**Instructions for high-quality response:**
1. **Be Elaborated**: Provide detailed explanations with relevant examples and context
2. **Be Accurate**: Base your answer strictly on the provided context, cite specific information
3. **Be Feasible**: Offer practical, actionable information when applicable
4. **Be Efficient**: Structure your response clearly with key points highlighted
5. **Add Value**: Include relevant background information, implications, or related insights
6. **Use Structure**: Break down complex answers into clear sections or bullet points when appropriate

**Question:** {query}

**Context Information:**
{context}

**Your Response:**
Please provide a comprehensive answer that:
- Directly addresses the question
- Uses specific details and examples from the context
- Explains concepts thoroughly but concisely
- Highlights key takeaways or action items if applicable
- Maintains accuracy by staying within the provided information"""

        return enhanced_prompt
    
    def _format_response(self, response: str, context_data: dict, result: dict) -> str:
        """
        Format the response with additional metadata and structure
        
        Args:
            response: Raw response from LLM
            context_data: Context information used
            result: Result dictionary from query handler
            
        Returns:
            Formatted response string
        """
        # Add source references if available
        formatted_response = response
        
        if context_data.get('sources'):
            # Add section separator
            formatted_response += "\n\n---\n\n"
            formatted_response += "**📚 Sources Referenced:**\n"
            
            seen_sources = set()
            for idx, source in enumerate(context_data['sources'][:5], 1):  # Limit to top 5 sources
                source_key = f"{source.get('document', 'Unknown')}_{source.get('page', 'N/A')}"
                if source_key not in seen_sources:
                    seen_sources.add(source_key)
                    formatted_response += f"\n{idx}. **{source.get('document', 'Unknown Document')}**"
                    if source.get('page'):
                        formatted_response += f" (Page {source.get('page')})"
        
        # Add confidence indicator if available
        confidence = result.get('confidence', 0.0)
        if confidence > 0:
            confidence_emoji = "🟢" if confidence > 0.8 else "🟡" if confidence > 0.6 else "🟠"
            formatted_response += f"\n\n{confidence_emoji} *Confidence: {confidence:.0%}*"
        
        return formatted_response
    
    def _assess_context_quality(self, chunks: List) -> float:
        """
        Assess the quality of retrieved context chunks
        
        Args:
            chunks: List of retrieved chunks with scores
            
        Returns:
            Quality score between 0 and 1
        """
        if not chunks:
            return 0.0
        
        # Calculate average similarity score
        scores = [chunk.get('score', 0.0) for chunk in chunks if 'score' in chunk]
        if not scores:
            return 0.5  # Default moderate quality
        
        avg_score = sum(scores) / len(scores)
        
        # Normalize to 0-1 range (assuming scores are similarity scores)
        quality = min(max(avg_score, 0.0), 1.0)
        
        return quality
    
    def query(self, query: str, chat_history: List = None) -> Tuple[str, List]:
        """
        Process a user query and return response
        
        Args:
            query: User query
            chat_history: Previous chat history
            
        Returns:
            (response_text, updated_chat_history)
        """
        try:
            if not query or not query.strip():
                return "", chat_history or []
            
            self.logger.info(f"Processing query: {query[:100]}...")
            start_time = time.time()
            
            # Step 1: Retrieve relevant chunks (increased for more comprehensive answers)
            self.logger.info("Retrieving relevant chunks...")
            
            # Check if any documents are indexed
            try:
                collection_count = self.vector_store.collection.count()
                self.logger.info(f"Total chunks in database: {collection_count}")
                
                if collection_count == 0:
                    response = """📚 **No Documents Uploaded**

It appears that no documents have been uploaded yet. 

**To get started:**
1. Go to the "📤 Upload Documents" tab
2. Select one or more PDF files
3. Click "Process Document(s)"
4. Wait for processing to complete
5. Return to the Chat tab to ask questions

Upload your documents first, and I'll be ready to answer your questions!"""
                    return response, chat_history or []
            except Exception as e:
                self.logger.warning(f"Could not check collection count: {e}")
            
            retrieved_chunks = self.retriever.retrieve(
                query=query,
                top_k=self.config.get('retrieval.search.top_k', 10)  # Increased from 5 to 10 for more context
            )
            
            self.logger.info(f"Retrieved {len(retrieved_chunks) if retrieved_chunks else 0} chunks")
            
            if not retrieved_chunks or len(retrieved_chunks) == 0:
                # Log for debugging
                self.logger.warning(f"No chunks retrieved for query: {query}")
                
                response = f"""📚 **Insufficient Information Available**

I couldn't find relevant information in the uploaded documents to answer your question comprehensively. 

**Your question:** {query}

**Suggestions:**
- Ensure you've uploaded documents that contain information about this topic
- Try rephrasing your question with different keywords
- Check if the topic is covered in your documents
- Upload additional relevant documents if needed

Would you like to try asking in a different way?"""
                return response, chat_history or []
            
            # Step 2: Build context
            self.logger.info("Building context...")
            context_data = self.context_builder.build_context(query, retrieved_chunks)
            
            # Assess context quality
            context_quality = self._assess_context_quality(retrieved_chunks)
            self.logger.info(f"Context quality: {context_quality:.2f}")
            
            # Warn if context quality is low
            quality_note = ""
            if context_quality < 0.6:
                quality_note = "\n\n⚠️ *Note: The available information may be limited. The answer is based on the best matching content found.*\n"
            
            # Step 3: Generate response with enhanced instructions
            self.logger.info("Generating response...")
            
            # Build enhanced prompt for better answers
            enhanced_query = self._build_enhanced_prompt(query, context_data['context'])
            
            result = self.query_handler.answer_query(
                query=enhanced_query,
                context=context_data['context'],
                sources=context_data['sources'],
                include_sources=True
            )
            
            response = result['response']
            
            # Enhance response with metadata
            response = quality_note + self._format_response(response, context_data, result)
            
            response_time = time.time() - start_time
            
            # Log to history
            self.feedback_store.add_query_history(
                query=query,
                response=response,
                confidence=result.get('confidence', 0.0),
                sources=str(context_data['sources']),
                response_time=response_time
            )
            
            self.logger.info(f"Query processed in {response_time:.2f}s")
            
            return response, chat_history or []
            
        except Exception as e:
            self.logger.error(f"Error processing query: {e}", exc_info=True)
            error_response = f"""❌ **Error Processing Your Query**

An unexpected error occurred while processing your question.

**Error Details:** {str(e)}

**What you can try:**
- Rephrase your question
- Check if documents are properly uploaded
- Try a simpler query first
- Contact support if the issue persists

I'm here to help once the issue is resolved!"""
            return error_response, chat_history or []
    
    def submit_feedback(self, query: str, response: str, is_helpful: bool, comment: str = ""):
        """Submit user feedback"""
        try:
            self.feedback_store.add_feedback(
                query=query,
                response=response,
                is_helpful=is_helpful,
                comment=comment
            )
            return "✅ Feedback submitted. Thank you!"
        except Exception as e:
            self.logger.error(f"Error submitting feedback: {e}")
            return "❌ Error submitting feedback."
    
    def get_stats(self) -> str:
        """Get system statistics"""
        try:
            doc_stats = self.document_store.get_document_stats()
            feedback_stats = self.feedback_store.get_feedback_stats()
            vector_count = self.vector_store.get_count()
            
            stats = f"""
### 📊 System Statistics

**Documents:**
- Total Documents: {doc_stats['total_documents']}
- Total Chunks: {doc_stats['total_chunks']}
- Total Size: {doc_stats['total_size_mb']} MB
- Vector Store Count: {vector_count}

**Performance:**
- Total Queries: {feedback_stats['total_queries']}
- Average Response Time: {feedback_stats['average_response_time']:.3f}s

**Feedback:**
- Total Feedback: {feedback_stats['total_feedback']}
- Average Rating: {feedback_stats['average_rating']}/5.0
- Helpful Responses: {feedback_stats['helpful_count']}
"""
            return stats
        except Exception as e:
            return f"Error getting stats: {e}"
    
    def list_documents(self) -> str:
        """List all uploaded documents"""
        try:
            documents = self.document_store.list_documents()
            
            if not documents:
                return "No documents uploaded yet."
            
            doc_list = "### 📚 Uploaded Documents\n\n"
            for doc in documents:
                doc_list += f"- **{doc['file_name']}**\n"
                doc_list += f"  - Pages: {doc['num_pages']}, Chunks: {doc['num_chunks']}\n"
                doc_list += f"  - Uploaded: {doc['upload_date'][:10]}\n\n"
            
            return doc_list
        except Exception as e:
            return f"Error listing documents: {e}"
    
    def create_ui(self):
        """Create Gradio interface"""
        
        with gr.Blocks(title="Local AI Engine to Search SPD information") as interface:
            gr.Markdown("""
            # 🤖 Local AI Engine to Search SPD information
            ### High-Performance Document-Based AI Assistant
            
            **Enhanced Features:**
            - 📊 **Elaborated Answers**: Comprehensive, detailed responses with examples
            - 🎯 **Accurate Information**: Responses strictly based on your documents
            - ✅ **Feasible Solutions**: Practical, actionable information
            - ⚡ **Efficient Retrieval**: Fast semantic search with intelligent re-ranking
            - 📚 **Source Citations**: Every answer includes source references
            - 🔍 **Context Quality**: Transparency about information completeness
            
            Upload your documents and get intelligent, detailed answers in seconds!
            """)
            
            with gr.Tabs():
                # Chat Tab
                with gr.Tab("💬 Chat"):
                    chatbot = gr.Chatbot(
                        height=500,
                        label="Conversation"
                    )
                    
                    with gr.Row():
                        query_input = gr.Textbox(
                            placeholder="Ask a question about your documents...",
                            label="Your Question",
                            lines=2,
                            scale=4
                        )
                        submit_btn = gr.Button("Send", variant="primary", scale=1)
                    
                    clear_btn = gr.Button("Clear Chat")
                
                # Upload Tab
                with gr.Tab("📤 Upload Documents"):
                    gr.Markdown("### Upload PDF Documents")
                    gr.Markdown("You can upload multiple PDFs at once. Each will be processed separately.")
                    
                    file_input = gr.File(
                        label="Select PDF File(s)",
                        file_types=[".pdf"],
                        type="filepath",
                        file_count="multiple"  # Enable multiple file upload
                    )
                    
                    upload_btn = gr.Button("Process Document(s)", variant="primary")
                    upload_status = gr.Textbox(
                        label="Processing Status",
                        lines=10,
                        interactive=False
                    )
                
                # Settings Tab
                with gr.Tab("⚙️ Settings"):
                    with gr.Row():
                        with gr.Column():
                            gr.Markdown("### 📊 System Statistics")
                            system_info = gr.Textbox(
                                value=self.get_stats(),
                                label="Performance Metrics",
                                lines=12,
                                interactive=False
                            )
                            refresh_stats_btn = gr.Button("🔄 Refresh Stats")
                        
                        with gr.Column():
                            gr.Markdown("### 📚 Document Library")
                            doc_list = gr.Textbox(
                                value=self.list_documents(),
                                label="Uploaded Documents",
                                lines=12,
                                interactive=False
                            )
                            refresh_docs_btn = gr.Button("🔄 Refresh Documents")
            
            # Event handlers
            def process_query(query, history):
                """Process user query and return properly formatted response"""
                if not query or not query.strip():
                    return "", history if history else []
                
                response_text, _ = self.query(query, history)
                
                # Format for Gradio Chatbot component
                if history is None:
                    history = []
                
                # Append new message pair in proper format
                history.append({"role": "user", "content": query})
                history.append({"role": "assistant", "content": response_text})
                
                return "", history
            
            submit_btn.click(
                fn=process_query,
                inputs=[query_input, chatbot],
                outputs=[query_input, chatbot]
            )
            
            query_input.submit(
                fn=process_query,
                inputs=[query_input, chatbot],
                outputs=[query_input, chatbot]
            )
            
            clear_btn.click(
                fn=lambda: None,
                outputs=[chatbot]
            )
            
            # Upload handler for multiple files
            def process_uploads(files):
                """Process multiple uploaded files"""
                if not files:
                    return "❌ No files selected"
                
                # Handle both single file and multiple files
                if not isinstance(files, list):
                    files = [files]
                
                results = []
                total_files = len(files)
                
                for idx, file_path in enumerate(files, 1):
                    results.append(f"\n{'='*60}")
                    results.append(f"Processing file {idx}/{total_files}: {Path(file_path).name}")
                    results.append(f"{'='*60}\n")
                    
                    success, message = self.process_document(file_path)
                    results.append(message)
                
                results.append(f"\n{'='*60}")
                results.append(f"✅ Completed processing {total_files} file(s)")
                results.append(f"{'='*60}")
                
                return "\n".join(results)
            
            upload_btn.click(
                fn=process_uploads,
                inputs=[file_input],
                outputs=[upload_status]
            )
            
            refresh_stats_btn.click(
                fn=self.get_stats,
                outputs=[system_info]
            )
            
            refresh_docs_btn.click(
                fn=self.list_documents,
                outputs=[doc_list]
            )
        
        return interface
    
    def launch(self, share: bool = False):
        """Launch the chatbot interface"""
        ui_config = self.config.get_ui_config()
        
        interface = self.create_ui()
        
        self.logger.info("Launching Gradio interface...")
        
        interface.launch(
            server_name=ui_config.get('server_name', '127.0.0.1'),
            server_port=ui_config.get('server_port', 7860),
            share=share or ui_config.get('share', False),
            show_error=True,
            quiet=False
        )


def main():
    """Main entry point"""
    # Create chatbot instance
    chatbot = RAGChatbot()
    
    # Launch interface
    chatbot.launch(share=False)


if __name__ == "__main__":
    main()
