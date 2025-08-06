# Importamos las herramientas necesarias para construir nuestra API
from fastapi import FastAPI, HTTPException  # FastAPI nos ayuda a crear la API, HTTPException maneja errores.
from fastapi.responses import HTMLResponse, JSONResponse  # HTMLResponse para páginas web, JSONResponse para respuestas en formato JSON.
from fastapi.staticfiles import StaticFiles  # Para servir archivos estáticos
import pandas as pd  # Pandas nos ayuda a manejar datos en tablas, como si fuera un Excel.
import nltk  # NLTK es una librería para procesar texto y analizar palabras.
from nltk.tokenize import word_tokenize  # Se usa para dividir un texto en palabras individuales.
from nltk.corpus import wordnet  # Nos ayuda a encontrar sinonimos de palabras.
import os  # Para manejar operaciones del sistema de archivos

# Indicamos la ruta donde NLTK buscará los datos descargados en nuestro computador.
nltk.data.path.append('C:/Users/yeiso/AppData/Local/nltk_data')

# Descargamos las herramientas necesarias de NLTK para el análisis de palabras.
nltk.download('punkt')  # Paquete para dividir frases en palabras.
nltk.download('wordnet')  # Paquete para encontrar sinonimos de palabras en inglés.

# Función para cargar las películas desde un archivo CSV
def load_movies():
    # Leemos el archivo que contiene información de películas y seleccionamos las columnas más importantes
    df = pd.read_csv("Dataset/netflix_titles.csv")[['show_id', 'title', 'release_year', 'listed_in', 'rating', 'description']]
    
    # Renombramos las columnas para que sean más faciles de entender
    df.columns = ['id', 'title', 'year', 'category', 'rating', 'overview']
    
    # Llenamos los espacios vacíos con texto vacío y convertimos los datos en una lista de diccionarios 
    return df.fillna('').to_dict(orient='records')

# Cargamos las películas al iniciar la API para no leer el archivo cada vez que alguien pregunte por ellas.
movies_list = load_movies()

# Función para encontrar sinónimos de una palabra
def get_synonyms(word): 
    # Usamos WordNet para obtener distintas palabras que significan lo mismo.
    return {lemma.name().lower() for syn in wordnet.synsets(word) for lemma in syn.lemmas()}

# Creamos la aplicación FastAPI, que será el motor de nuestra API
# Esto inicializa la API con un nombre y una versión
app = FastAPI(title="Mi aplicación de Películas", version="1.0.0")

# Configurar archivos estáticos (por si necesitamos imágenes, CSS, etc.)
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Ruta de inicio: Cuando alguien entra a la API sin especificar nada, verá un mensaje de bienvenida.
@app.get('/', tags=['Home'])
def home():
    # Cuando entremos en el navegador a http://127.0.0.1:8000/ veremos un mensaje de bienvenida
    return HTMLResponse('<h1>Bienvenido a la API de Películas</h1><p>Visita <a href="/chat">el chat</a> para interactuar con el chatbot.</p>')

# Ruta para la interfaz de chat
@app.get("/chat", response_class=HTMLResponse, tags=["Interfaz"])
async def chat_interface():
    return """
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Chatbot de Películas</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .chat-container {
                background-color: white;
                border-radius: 10px;
                box-shadow: 0 0 10px rgba(0,0,0,0.1);
                padding: 20px;
                height: 500px;
                display: flex;
                flex-direction: column;
            }
            .chat-messages {
                flex-grow: 1;
                overflow-y: auto;
                margin-bottom: 15px;
                border-bottom: 1px solid #eee;
                padding-bottom: 15px;
            }
            .message {
                margin-bottom: 10px;
                padding: 8px 12px;
                border-radius: 18px;
                max-width: 70%;
            }
            .user-message {
                background-color: #007bff;
                color: white;
                margin-left: auto;
                border-bottom-right-radius: 5px;
            }
            .bot-message {
                background-color: #e9ecef;
                color: black;
                margin-right: auto;
                border-bottom-left-radius: 5px;
            }
            .movie-item {
                margin: 10px 0;
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 5px;
                background-color: #f9f9f9;
            }
            #query-input {
                width: calc(100% - 90px);
                padding: 10px;
                border: 1px solid #ddd;
                border-radius: 20px;
                margin-right: 10px;
            }
            #send-button {
                width: 70px;
                padding: 10px;
                background-color: #007bff;
                color: white;
                border: none;
                border-radius: 20px;
                cursor: pointer;
            }
            .input-container {
                display: flex;
            }
            h1 {
                color: #333;
                text-align: center;
            }
        </style>
    </head>
    <body>
        <h1>Chatbot de Películas</h1>
        <div class="chat-container">
            <div class="chat-messages" id="chat-messages">
                <div class="message bot-message">
                    ¡Hola! Soy tu asistente de películas. Puedes preguntarme por películas de acción, comedia, drama, etc.
                </div>
            </div>
            <div class="input-container">
                <input type="text" id="query-input" placeholder="Escribe tu consulta (ej: películas de acción)...">
                <button id="send-button">Enviar</button>
            </div>
        </div>
        
        <script>
            const input = document.getElementById('query-input');
            const button = document.getElementById('send-button');
            const chatMessages = document.getElementById('chat-messages');
            
            function addMessage(text, isUser) {
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
                messageDiv.textContent = text;
                chatMessages.appendChild(messageDiv);
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }
            
            function displayMovies(movies) {
                if (movies.length === 0) {
                    addMessage("No encontré películas relacionadas.", false);
                    return;
                }
                
                addMessage("Aquí tienes algunas películas relacionadas:", false);
                
                movies.forEach(movie => {
                    const movieDiv = document.createElement('div');
                    movieDiv.className = 'movie-item';
                    movieDiv.innerHTML = `
                        <strong>${movie.title}</strong> (${movie.year})<br>
                        <em>Categorías:</em> ${movie.category}<br>
                        <em>Rating:</em> ${movie.rating}<br>
                        <em>Descripción:</em> ${movie.overview}
                    `;
                    chatMessages.appendChild(movieDiv);
                });
                
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }
            
            button.addEventListener('click', async () => {
                const query = input.value.trim();
                if (query) {
                    addMessage(query, true);
                    input.value = '';
                    
                    try {
                        const response = await fetch(`/chatbot?query=${encodeURIComponent(query)}`);
                        const data = await response.json();
                        
                        if (data.películas && data.películas.length > 0) {
                            displayMovies(data.películas);
                        } else {
                            addMessage(data.respuesta, false);
                        }
                    } catch (error) {
                        addMessage("Lo siento, hubo un error al procesar tu solicitud.", false);
                        console.error(error);
                    }
                }
            });
            
            input.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    button.click();
                }
            });
        </script>
    </body>
    </html>
    """

# Obteniendo la lista de películas
# Creamos una ruta para obtener todas las películas

# Ruta para obtener todas las películas disponibles
@app.get('/movies', tags=['Movies'])
def get_movies():
    # Si hay películas, las enviamos, si no, mostramos un error
    return movies_list or HTTPException(status_code=500, detail="No hay datos de películas disponibles")

# Ruta para obtener una película específica según su ID
@app.get('/movies/{id}', tags=['Movies'])
def get_movie(id: str):
    # Buscamos en la lista de películas la que tenga el mismo ID
    return next((m for m in movies_list if m['id'] == id), {"detalle": "película no encontrada"})

# Ruta del chatbot que responde con películas según palabras clave de la categoría
@app.get('/chatbot', tags=['Chatbot'])
def chatbot(query: str):
    # Dividimos la consulta en palabras clave, para entender mejor la intención del usuario
    query_words = word_tokenize(query.lower())
    
    # Buscamos sinónimos de las palabras clave para ampliar la búsqueda
    synonyms = {word for q in query_words for word in get_synonyms(q)} | set(query_words)
    
    # Filtramos la lista de películas buscando coincidencias en la categoría
    results = [m for m in movies_list if any(s in m['category'].lower() for s in synonyms)]
    
    # Si encontramos películas, enviamos la lista; si no, mostramos un mensaje de que no se encontraron coincidencias
    return JSONResponse(content={
        "respuesta": "Aquí tienes algunas películas relacionadas." if results else "No encontré películas en esa categoría.",
        "películas": results
    })
    
# Ruta para buscar películas por categoría específica
@app.get('/movies/by_category/', tags=['Movies'])
def get_movies_by_category(category: str):
    # Filtramos la lista de películas según la categoría ingresada
    return [m for m in movies_list if category.lower() in m['category'].lower()]