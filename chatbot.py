import os
from dotenv import load_dotenv 
import customtkinter as ctk
from google import genai
from google.genai import types

# 1. Carregar Variáveis de Ambiente
load_dotenv()

# 2. Inicializar o Cliente Gemini
# O cliente será inicializado apenas uma vez ao iniciar o aplicativo
try:
    client = genai.Client()
except Exception as e:
    print(f"Erro ao inicializar o cliente Gemini. Verifique a variável GEMINI_API_KEY no .env: {e}")
    client = None


# CLASSE PRINCIPAL DA APLICAÇÃO


class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # 3. Configurações da Janela
    
        ctk.set_appearance_mode("System") 
        ctk.set_default_color_theme("blue") 
        
        self.title("🤖 Chatbot Gemini (Feito por Caio)")
        self.geometry("640x480")
        
        # Variável do Chat: Armazena a sessão de conversa com o Gemini
        self.chat_session = client.chats.create(model="gemini-2.5-flash") if client else None

        self.create_widgets()

    def create_widgets(self):
        # Configuração da grade para expansão
        self.grid_rowconfigure(0, weight=1)  # Linha do TextBox expande
        self.grid_rowconfigure(1, weight=0)  # Linha do Input/Botão não expande
        self.grid_columnconfigure(0, weight=1)

        ## (Alternador de Tema)
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="new")
        header_frame.grid_columnconfigure(0, weight=1)
        
        # 4. Alternador de Tema (Switch)
        self.theme_switch = ctk.CTkSwitch(
            header_frame,
            text="Modo Escuro",
            command=self.change_appearance_mode_event
        )
        self.theme_switch.grid(row=0, column=1, padx=10, pady=5, sticky="ne")


        # 5. Área de Exibição das Mensagens (TextBox)
        self.textbox = ctk.CTkTextbox(
            self, 
            state="disabled",
            fg_color=("white", "gray20"),
            font=ctk.CTkFont(family="Arial", size=14, weight="normal") 
        )
        # O TextBox é posicionado abaixo do header_frame
        self.textbox.grid(row=0, column=0, padx=10, pady=(40, 5), sticky="nsew") 

        # 6. Frame para o Input e Botão
        input_frame = ctk.CTkFrame(self)
        input_frame.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1) 
        
        # Campo de Entrada (Entry)
        self.user_input = ctk.CTkEntry(
            input_frame, 
            placeholder_text="Digite sua mensagem...",
            corner_radius=10
        )
        self.user_input.grid(row=0, column=0, padx=(10, 5), pady=10, sticky="ew")
        self.user_input.bind("<Return>", self.send_message) 

        # Botão de Envio (Button)
        self.send_button = ctk.CTkButton(
            input_frame, 
            text="Enviar",
            command=self.send_message,
            corner_radius=10
        )
        self.send_button.grid(row=0, column=1, padx=(0, 10), pady=10)
        
        # Mensagem inicial
        self.display_message("Chat Bot", "Olá! Sou o Gemini. Como posso te ajudar hoje?")


    ## MÉTODO: Alternar Modo Claro/Escuro
    def change_appearance_mode_event(self):
        """Alterna entre os modos Claro e Escuro."""
        if self.theme_switch.get() == 1:
            ctk.set_appearance_mode("Dark")
        else:
            ctk.set_appearance_mode("Light")


    ## MÉTODO CORRIGIDO: Display com Tags de Cor (Sem o parâmetro 'font')
    def display_message(self, sender, message):
        """
        Insere uma nova mensagem na caixa de texto com tags de cor.
        Corrigido para evitar o erro de 'font' no CTkTextbox.
        """
        self.textbox.configure(state="normal")
        
        # 1. Define as cores
        if sender == "Você":
            tag_color = "green"  
        elif sender == "Chat Bot":
            tag_color = "blue"   
        else:
            tag_color = "red"    

        # 2. Configura a tag de cor (Foreground - Cor da fonte)
        # SOLUÇÃO: Apenas cor é usada no tag_config para evitar o erro de escalonamento.
        self.textbox.tag_config(sender, foreground=tag_color)
        
        # 3. Insere o Remetente aplicando a tag
        self.textbox.insert("end", f"[{sender}]: ", (sender,)) 

        # 4. Insere o Conteúdo da Mensagem 
        self.textbox.insert("end", f"{message}\n\n")

        self.textbox.configure(state="disabled")
        self.textbox.see("end") 


    def send_message(self, event=None):
        """Função que gerencia o envio de mensagens para o Gemini."""
        user_text = self.user_input.get()
        
        if not user_text or not self.chat_session:
            return

        self.display_message("Você", user_text)
        self.user_input.delete(0, ctk.END)
        
        try:
            # Desativa o botão temporariamente para evitar cliques duplos enquanto espera a API
            self.send_button.configure(state="disabled", text="Aguarde...")
            
            response = self.chat_session.send_message(user_text)
            self.display_message("Chat Bot", response.text)

        except Exception as e:
            error_msg = f"Erro na API: {e}. Verifique sua cota ou conexão."
            self.display_message("ERRO", error_msg)
        finally:
            # Reativa o botão
            self.send_button.configure(state="normal", text="Enviar")


# INICIALIZAÇÃO

if __name__ == "__main__":
    if client:
        app = ChatApp()
        app.mainloop()
    else:
        print("\nO aplicativo não pode iniciar. Verifique se a variável GEMINI_API_KEY está configurada corretamente.")