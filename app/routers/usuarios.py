# app/routers/usuarios.py
from fastapi import APIRouter, Depends, HTTPException, Path
from ..models import UsuarioLogin, UsuarioCadastro
from ..auth import get_usuario, gerar_hash, autenticar_usuario, criar_token, get_usuario_atual, listarUsuarios, deletarUsuario
from ..database import usuarios
from ..config import ACCESS_TOKEN_EXPIRE_MINUTES
from datetime import timedelta
from ..viacep import buscar_cep



router = APIRouter(prefix="/usuarios", tags=["Usuários"])

@router.get("/test")
def test():
    return {"mensagem": "OK, tudo certo!"}

@router.get("/")
def usuarioslist():
    dados = listarUsuarios()
    return dados

# @router.put("/{user_id}")
# def usuariosmodify():
#     dados = modificarUsuarios()
#     return dados

@router.delete("/{username}")
def usuariodelete(username: str = Path(..., description="Username do usuário a ser deletado."), usuario_atual=Depends(get_usuario_atual)):
    if username == usuario_atual['username']:
        raise HTTPException(status_code=403, detail='Não é possível se auto deletar.')
    usuario = get_usuario(username)
    if not usuario:
        raise HTTPException(status_code=400, detail='Usuário não foi encontrado.')
    
    usuarios.delete_one({"username": username})
    return {"message": "usuário deletado."}

@router.post("/registro")
def registrar(usuariox: UsuarioCadastro):
#def registrar(usuariox: UsuarioCadastro, usuario=Depends(get_usuario_atual)):
    userData = get_usuario(usuariox.username)
    if userData:
        raise HTTPException(status_code=400, detail='Usuário já existe')
    hash_senha = gerar_hash(usuariox.password)

    dadosCep = buscar_cep(usuariox.cep)
    # chamar o viacep
    # adicionar no insert_one os demais dados
    usuarios.insert_one({
        "username":usuariox.username, 
        "password": hash_senha,
        "cep": usuariox.cep,
        "numero": usuariox.numero,
        "complemento": usuariox.complemento,
        "logradouro": dadosCep["logradouro"],
        "bairro": dadosCep["bairro"],
        "localidade": dadosCep["localidade"],
        "uf": dadosCep["uf"],
    })

    return {"mensagem": "Usuário registrado com sucesso!"} 

@router.post("/login")
def logar(usuario: UsuarioLogin):
    autenticado = autenticar_usuario(usuario.username, usuario.password)

    if not autenticado:
        raise HTTPException(status_code=400, detail='Usuário ou Senha Inválidos')

    access_token = criar_token(
        data={"sub":autenticado["username"]},
        expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )

    return {"token": access_token, "expires": timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)} 