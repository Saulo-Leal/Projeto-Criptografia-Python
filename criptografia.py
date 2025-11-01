#estou usando este https://pypi.org/project/cryptography/ modulo
#use pip install cryptography
#grupo = saulo leal, Vinicius gabriel, Ualace
import hashlib
import sys
import os
import base64
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding

MAX_TENTATIVAS = 3
DISTANCIA_COSTA_FILE = "distancia_costa.txt"
CONTAS_FILE = "contas.txt"

def carregar_contas():
    try:
        with open("contas.txt", "r") as arquivo:
            linhas = arquivo.readlines()
            for i in range(0, len(linhas), 2):
                if i + 1 < len(linhas):
                    login = linhas[i].strip()
                    senha_criptografada = linhas[i + 1].strip()
                    dados_contas[login] = senha_criptografada
    except FileNotFoundError:
        pass

def salvar_conta(login, senha_criptografada):
    with open("contas.txt", "a") as arquivo:
        arquivo.write(f"{login}\n{senha_criptografada}\n")

def limpar_arquivo_contas():
    with open(CONTAS_FILE, "w") as arquivo:
        arquivo.truncate(0)

def criar_conta():
    limpar_opcao = input("Deseja limpar o arquivo de contas? (S para Sim, qualquer outra tecla para Não): ")
    if limpar_opcao.lower() == "s":
        limpar_arquivo_contas()
        print("Arquivo de contas limpo.")

    login = input("Digite o nome de usuário (S - para sair ): ")
    
    if (login.lower() == "s") :
        return

    # Verifica se o login já está em uso
    if login in dados_contas:
        print("Este nome de usuário já está em uso. Escolha outro nome de usuário.")
        return(criar_conta())
    
    senha = input("Digite a senha: ")
    
    # Verifica se a senha já está em uso
    senha_bytes = senha.encode('utf-8')
    senha_criptografada = hashlib.new('ripemd160', senha_bytes).hexdigest()
    if any(senha_criptografada == senha_criptografada_salva for senha_criptografada_salva in dados_contas.values()):
        print("A senha já está em uso. Escolha outra senha.")
        return(criar_conta())

    dados_contas[login] = senha_criptografada
    salvar_conta(login, senha_criptografada)
    print("Conta criada com sucesso!")

def carregar_distancia_costa():
    try:
        with open(DISTANCIA_COSTA_FILE, "r") as arquivo:
            distancia = float(arquivo.read())
            return distancia
    except FileNotFoundError:
        return None

def salvar_distancia_costa(distancia):
    with open(DISTANCIA_COSTA_FILE, "w") as arquivo:
        arquivo.write(str(distancia))

def chamar_login():
    tentativas = 0

    while tentativas < MAX_TENTATIVAS:
        print("1. Login")
        print("2. Criar conta")
        print("3. Sair")
        escolha = input("Escolha uma opção: ")

        if escolha == "1":
            login = input("Digite o nome de usuário: ")
            senha = input("Digite a senha: ")

            if login in dados_contas and dados_contas[login] == hashlib.new('ripemd160', senha.encode('utf-8')).hexdigest():
                print("Login bem-sucedido!")

                distancia_antiga = carregar_distancia_costa()
                print('Ultima distância entrada:', distancia_antiga)
                distancia_costa = float(input("Digite a nova quantidade de quilômetros da costa: "))
                
                if distancia_antiga is not None and (distancia_costa < 50):
                    print("O BARCO ESTÁ FORA DOS PARÂMETROS, REAJUSTE IMEDIATO DE POSIÇÃO NECESSÁRIO")

                salvar_distancia_costa(distancia_costa)

                break
            else:
                print("Login ou senha incorretos. Tente novamente.")
                tentativas += 1
        elif escolha == "2":
            criar_conta()
        elif escolha == "3":
            print("Saindo do programa.")
            sys.exit(0)
        else:
            print("Opção inválida. Tente novamente.")

    if tentativas == MAX_TENTATIVAS:
        print("Número máximo de tentativas excedido. O programa será encerrado.")
        sys.exit(0)

def recebeModo():
    while True:
        option = input("Você quer Criptografar (C) ou Descriptografar (D): ").strip().lower()
        if option == 'c' or option == 'criptografar' or option == 'd' or option == 'descriptografar':
            return option
        print("Entrada inválida. Escolha entre 'Criptografar (C)' ou 'Descriptografar (D)'.")

class AesHelper():
    def __init__(self, key, iv):
        self.key = key
        self.iv = iv
        self.cipher = Cipher(algorithms.AES(self.key), modes.CBC(self.iv))

    def encrypt(self, message):
        padder = padding.PKCS7(128).padder()
        message = padder.update(message.encode("utf-8")) + padder.finalize()
        encryptor = self.cipher.encryptor()
        return encryptor.update(message)

    def decrypt(self, message):
        decryptor = self.cipher.decryptor()
        decrypted_bytes = decryptor.update(message) + decryptor.finalize()
        unpadder = padding.PKCS7(128).unpadder()
        try:
            unpadded_data = unpadder.update(decrypted_bytes) + unpadder.finalize()
            return unpadded_data.decode("utf-8")
        except ValueError:
            return None
        
def carregar_chave_iv():
    if os.path.exists('chave_iv.txt'):
        with open('chave_iv.txt', 'r') as arquivo:
            linhas = arquivo.readlines()
            if len(linhas) >= 2:
                key = base64.b64decode(linhas[0].strip())
                iv = base64.b64decode(linhas[1].strip())
                return key, iv
    return None, None

def salvar_chave_iv(chave, iv):
    with open('chave_iv.txt', 'w') as arquivo:
        arquivo.write(base64.b64encode(chave).decode('utf-8') + '\n')
        arquivo.write(base64.b64encode(iv).decode('utf-8') + '\n')

def main():
    key = None
    usar_chave_iv_sessao_passada = input("Deseja usar a chave e IV da sessão passada? (S para Sim, qualquer outra tecla para Não): ").strip().lower()

    if usar_chave_iv_sessao_passada == 's':
        key, iv = carregar_chave_iv()
    else:
        key = os.urandom(32)
        iv = os.urandom(16)
        salvar_chave_iv(key, iv)

    while True:
        

        modo = recebeModo()
        print('essa é a chave: ', key)
        print('esse é a IV: ', iv)

        if modo == 'c' or modo == 'criptografar':
            mensagem = input("Digite a mensagem a ser criptografada (máximo de 128 caracteres): ")
            if len(mensagem) > 128:
                print("A mensagem excede o limite de 128 caracteres. Por favor, digite uma mensagem mais curta.")
                continue

            aes = AesHelper(key, iv)
            criptografado = aes.encrypt(mensagem)
            print('Mensagem criptografada:', base64.b64encode(criptografado).decode('utf-8'))

        elif modo == 'd' or modo == 'descriptografar':
            mensagem = input("Digite a mensagem criptografada (base64-encoded): ")
            try:
                ciphertext = base64.b64decode(mensagem)
            except:
                print("Entrada inválida. Certifique-se de que a mensagem esteja em base64.")
                continue
            aes = AesHelper(key, iv)
            descriptografado = aes.decrypt(ciphertext)

            if descriptografado is not None:
                print('Mensagem descriptografada:', descriptografado)
            else:
                print('A descriptografia falhou. Verifique a senha e a mensagem.')


        opcao = input("Deseja realizar a operação inversa? (S para Sim, qualquer outra tecla para Não): ").strip().lower()
        if opcao != 's':
            print('Saindo do programa.')
            break

dados_contas = {}
carregar_contas()
chamar_login()
main()
