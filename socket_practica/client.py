# client.py
import socket
import gradio as gr

HOST = '127.0.0.1'  # coincide con server.py
PORT = 5000

def main():
    print("Cliente de Math Service. Escribe 'quit' para terminar.")
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((HOST, PORT))
            while True:
                user = input("Ingrese request (ej: 8,2,add) o 'quit': ").strip()
                if not user:
                    continue
                s.sendall((user + '\n').encode('utf-8'))
                data = s.recv(1024)
                if not data:
                    print("Servidor cerró la conexión.")
                    break
                resp = data.decode('utf-8').strip()
                print("Respuesta del servidor:", resp)
                if user.lower() == 'quit':
                    print("Sesión finalizada por el cliente.")
                    break
    except ConnectionRefusedError:
        print(f"No se pudo conectar a {HOST}:{PORT}. Asegúrate de que el servidor esté corriendo.")
    except KeyboardInterrupt:
        print("\nCliente terminado por teclado.")

if __name__ == '__main__':
    main()


# Interfaz de Gradio
with gr.Blocks(title="Cliente Gráfico - Servicio Matemático") as demo:
    gr.Markdown("## 🧮 Cliente Gráfico para Servicio Matemático Concurrente")
    gr.Markdown("Este cliente se conecta al servidor TCP en `127.0.0.1:5000`.")

    with gr.Row():
        num1 = gr.Number(label="Número 1", value=10)
        num2 = gr.Number(label="Número 2", value=2)
        op = gr.Dropdown(choices=["add", "sub", "mul", "div"], value="add", label="Operación")

    output = gr.Textbox(label="Respuesta del servidor", interactive=False)

    with gr.Row():
        submit_btn = gr.Button("Enviar operación")
        close_btn = gr.Button("Cerrar conexión", variant="stop")

    submit_btn.click(
        fn=connect_and_send,
        inputs=[num1, num2, op],
        outputs=output
    )

    close_btn.click(
        fn=close_connection,
        outputs=output
    )

# if __name__ == "__main__":
#     demo.launch()
if __name__ == "__main__":
    demo.queue()
    demo.launch(share=True)
