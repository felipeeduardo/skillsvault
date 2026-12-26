import test from "node:test";
import assert from "node:assert/strict";

test("página inicial em português", async () => {
  const response = await fetch("http://127.0.0.1:3000/");
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /<html lang="pt-BR"/);
  assert.match(html, /<h1[^>]*>SkillVault<\/h1>/);
});
