import test from "node:test";
import assert from "node:assert/strict";

test("página inicial em português", async () => {
  const response = await fetch("http://127.0.0.1:3000/");
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /<html lang="pt-BR"/);
  assert.match(html, /<h1[^>]*>SkillVault<\/h1>/);
});

test("catálogo responde sem erro da API", async () => {
  const response = await fetch("http://127.0.0.1:3000/skills?q=teste");
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /Catálogo de skills/);
  assert.doesNotMatch(html, /Catálogo indisponível/);
});

test("conta exige sessão e impede solicitações de outra origem", async () => {
  const base = "http://127.0.0.1:3000";
  const page = await fetch(base + "/login");
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Criar conta/);
  const me = await fetch(base + "/api/account/me");
  assert.equal(me.status, 401);
  assert.match(me.headers.get("cache-control"), /no-store/);
  for (const [origin, status] of [["https://example.org",403],[base,422]]) {
    const response = await fetch(base + "/api/account/login", {
      method: "POST",
      headers: {origin,"X-SkillVault":"1","Content-Type":"application/json"},
      body: JSON.stringify({email:"invalid",password:"nao-exibir"}),
    });
    assert.equal(response.status,status);
    assert.doesNotMatch(await response.text(), /nao-exibir/);
  }
});

test("painel não entrega dados editoriais sem sessão", async () => {
  const base = "http://127.0.0.1:3000";
  const page = await fetch(base + "/admin");
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Painel editorial/);
  for (const path of ["skills","audit"]) {
    const result = await fetch(base + "/api/admin/" + path);
    assert.equal(result.status, 401);
    assert.match(result.headers.get("cache-control"), /no-store/);
  }
});

test("biblioteca não expõe favoritos sem sessão", async () => {
  const base = "http://127.0.0.1:3000";
  const page = await fetch(base + "/library");
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Minha biblioteca/);
  const id = "00000000-0000-4000-8000-000000000001";
  for (const method of ["GET","POST","DELETE"]) {
    const response = await fetch(base + "/api/favorites" + (method === "DELETE" ? "/" + id : ""), {
      method, headers: {origin:base,"X-SkillVault":"1","Content-Type":"application/json"},
      body: method === "GET" ? undefined : JSON.stringify({skill_id:id}),
    });
    assert.equal(response.status,401);
    assert.match(response.headers.get("cache-control"), /no-store/);
  }
});

test("Builder público valida o exemplo e não salva a prévia", async () => {
  const base = "http://127.0.0.1:3000";
  const page = await fetch(base + "/builder");
  assert.equal(page.status, 200);
  assert.match(await page.text(), /Tema da reunião/);
  const preview = values => fetch(base + "/api/preview/example", {
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({values}),
  });
  assert.equal((await preview({})).status,422);
  const response = await preview({tema:"Planejamento",limite:3,tarefas:false});
  assert.equal(response.status,200);
  assert.match(response.headers.get("cache-control"), /no-store/);
  const {text} = await response.json();
  assert.match(text,/Planejamento/);
  assert.match(text,/Máximo de itens: 3/);
  assert.match(text,/responsáveis: não/);
});

test("editor valida cabeçalho e mantém HTML e recursos externos inativos", async () => {
  const preview = markdown => fetch("http://127.0.0.1:3000/api/preview/editor", {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({markdown}),
  });
  const invalid = await preview("sem cabeçalho");
  assert.equal(invalid.status,422);
  assert.equal((await invalid.json()).detail.line,1);
  const response = await preview("---\nname: teste\ndescription: Exemplo\n---\n# Texto\n\n<script>alert(1)</script>\n![foto](https://example.org/imagem)");
  assert.equal(response.status,200);
  assert.match(response.headers.get("cache-control"),/no-store/);
  const {html} = await response.json();
  assert.match(html, /<h1>Texto<\/h1>/);
  assert.doesNotMatch(html, /<(script|img|iframe)\b/i);
});

test("Context Studio compõe apenas os blocos escolhidos", async () => {
  const base = "http://127.0.0.1:3000";
  const page = await fetch(base + "/context");
  assert.equal(page.status,200);
  assert.match(await page.text(),/Prévia editável/);
  const compose = data => fetch(base+"/api/preview/context",{
    method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data),
  });
  assert.equal((await compose({objective:"  "})).status,422);
  const result = await compose({objective:"Revisar",output:"Lista"});
  assert.equal(result.status,200);
  assert.match(result.headers.get("cache-control"),/no-store/);
  const {text} = await result.json();
  assert.match(text,/Formato da resposta/);
  assert.doesNotMatch(text,/Perfil informado|Material fornecido|Procedimento/);
});

test("cópias privadas exigem sessão em todas as rotas", async () => {
  const base="http://127.0.0.1:3000/api/copies";
  const id="/00000000-0000-4000-8000-000000000001";
  for (const [method,path] of [["GET",""],["POST",""],["GET",id],["PATCH",id],["DELETE",id+"?revision=1"],["GET",id+"/export"]]) {
    const response=await fetch(base+path,{
      method,headers:{origin:"http://127.0.0.1:3000","X-SkillVault":"1","Content-Type":"application/json"},
      body:method==="GET"?undefined:"{}",
    });
    assert.equal(response.status,401);
    assert.match(response.headers.get("cache-control"),/no-store/);
  }
});
