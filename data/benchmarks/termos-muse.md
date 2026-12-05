# Termos do Muse (Meta), clipes de vídeo gerados: consulta de 2026-12-05

Leitura feita por agente em 2026-12-05, a pedido do dono, durante o teste do Muse Video na conta dele. Não é parecer
jurídico. As citações vêm da cópia em texto da página, lida no navegador logado.

## Páginas lidas

- Termos do Muse: https://muse.ai/terms?locale=pt_BR
- Termos da Meta AI para o Brasil, lidos no mesmo dia, no navegador logado.

## O que dizem

1. **Dono do conteúdo:** "Você retém a propriedade de quaisquer direitos de propriedade intelectual que você tenha
   sobre o conteúdo que você criar ou compartilhar com o Muse ('Seu Conteúdo')". Os termos não falam de uso
   comercial das saídas, nem para liberar nem para proibir.
2. **Marca d'água e metadados:** é proibido que o usuário "Remova, desabilite, altere ou adultere qualquer marcação
   legível por máquina, marca d'água ou metadados incorporados pela Meta nas saídas do Muse, para identificar o
   conteúdo como gerado ou manipulado por IA". Os clipes saem com C2PA, e a montagem no ffmpeg recodifica o vídeo e
   perde esse metadado.
3. **Preço:** "A Meta pode decidir oferecer o Muse gratuitamente por um período limitado [...] ou pode decidir
   cobrar pelo uso do Muse". Os termos preveem uma "Assinatura do Muse".
4. **Remoção:** a Meta pode "remover, desabilitar ou restringir o acesso a qualquer conteúdo no Muse ou artefato
   criado com o Muse".
5. **Termos da Meta AI (Brasil):** quem envia mídia declara ter "os consentimentos das pessoas retratadas", e os
   termos proíbem conteúdo para "campanhas políticas ou lobby".

## Consequência para o projeto

- Clipe do Muse entra como `Generated`, `media: clip`, `provider: original`, com `origin` (Muse Video e a conversa
  de onde saiu). É ilustração, nunca registro (§2.4).
- **Item 2:** a recodificação perde o C2PA. O dono foi avisado em 2026-12-05 e decidiu seguir com o Muse na
  produção do Reel `sono-3h-pt`. Proposta, a decidir no gate 4: o post leva o rótulo de IA do Instagram e a
  divulgação de conteúdo sintético. Manter o C2PA no arquivo final pede outra montagem: fica como pendência.
- **Uso comercial:** não há liberação escrita, e o risco fica com o dono, como no Flow.
