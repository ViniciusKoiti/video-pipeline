# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
# corte do filme. C(entra, clipe, comeco, velocidade) ou H(entra, clipe, impacto no clipe, impacto na musica, velocidade)
b=lambda n:.385+n*.37281
C=lambda e,c,i,v=1.0,f=0:(e,c,i,v,f)
H=lambda e,c,ic,im,v=1.0,f=0:(e,c,max(0,ic-(im-e)*v),v,f)
CL=[C(0,'abre',0.0),C(1.0,'abre',2.15),
C(2.3,'ck',.25,1.1),C(b(8),'ck',1.43,1.1),C(b(11),'ch',.98,1.0),C(b(14),'ch',2.10,1.0),
H(b(16),'braco',1.96,b(16)+.17,1.0),C(b(18),'coluna',.66,1.25),H(7.84,'coluna',3.17,b(23),.96),
H(b(24),'balcao',1.71,b(26),1.1),C(10.65,'padeira',.75),C(b(32),'corrida',.05,1.28),
H(b(39),'parede',2.10,b(41),1.35),H(b(42)+.16,'roxos',.67,b(43),1.0),H(b(44)+.06,'degraus',2.72,b(45)+.0,1.0),H(b(46),'verdes',1.90,b(47)-.02,1.0),
H(b(48),'arrasto',1.58,b(50),1.0),C(19.6,'ombro',.62,1.95),C(20.0,'ombro',1.42,1.95),
C(b(55),'cofre',1.15,1.45),H(b(59),'baloes',2.36,b(61),1.5),H(b(62)+.2,'racha',3.36,26.13,1.2),
C(26.8,'pote',1.53,.64),C(27.45,'pote',3.53,.70),C(28.1,'fachada',.95,1.4),
H(b(78),'rasteira',1.68,b(80),1.9),C(b(81),'gelo',.9,1.9),
C(b(84.5),'pedreira',1.3,1.2),C(34.1,'tijolo',.97,1.05),H(35.2,'gigante',3.50,b(98),1.4),H(b(100),'punho',2.06,b(100.5),1.0),C(b(101),'ch',2.0,1.0),
H(38.65,'nasce',2.45,b(103),1.0),C(b(104),'cabo',.14,1.1),H(40.3,'verdes',1.90,b(108)-.0,1.0),H(40.85,'cabo',3.05,b(110),1.0),H(b(111),'roxos',2.04,b(112)-.2,1.0),
H(b(112),'keynes',2.72,43.1,1.3),H(43.3,'salta',2.92,43.93,1.2),C(43.95,'soco',1.42,1.05),
C(45.1,'sapato',.5,1.45),C(47.3,'olha',.35,1.25),C(49.2,'gira',1.75,1.45)]
PB=[(26.125,26.21)]   # dois quadros em preto e branco no estouro; no choque final passava do limite de claroes
SEMTREMOR={7.84,20.0}
ZOOM={20.0:(1.62,.69,.33),round(b(46),3):(1.42,.63,.42),40.3:(1.42,.63,.42),round(b(62)+.2,3):(1.36,.5,.635),34.1:(1.5,.46,.64),round(b(101),3):(1.45,.5,.30),round(b(8),3):(1.5,.5,.34),round(b(14),3):(1.45,.5,.30)}   # aproxima no rosto na batida
ALTO={'padeira':.80,'pote':.80,'olha':.80,'balcao':.86,'sapato':.27}

ALTOZ={round(b(8),3):.80,round(b(14),3):.80,round(b(101),3):.80,34.1:.80}   # letra mais baixa onde o zoom traz o rosto ou o tijolo para o meio
AVANCA={round(b(62)+.2,3):.13}   # aproximacao lenta (zoom por segundo) para o predio rachado nao parar
