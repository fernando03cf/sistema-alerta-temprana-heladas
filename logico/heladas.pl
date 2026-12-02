%% =====================================================================
%% MODULO LOGICO - Reglas de riesgo de helada (SWI-Prolog)
%%
%% Paradigma: programacion logica (Unidad 2 del curso).
%% Temas que se aplican: hechos, predicados, reglas, unificacion,
%% resolucion, control de ejecucion (corte !), listas e indeterminismo.
%%
%% Como usarlo:
%%   swipl logico/heladas.pl
%%   ?- riesgo(papa_norte, R).
%% =====================================================================


%% ---------------------------------------------------------------------
%% 1. HECHOS
%% ---------------------------------------------------------------------

% parcela(Nombre, Cultivo, Etapa).
parcela(papa_norte,   papa,   floracion).
parcela(haba_sur,     haba,   crecimiento).
parcela(quinua_alta,  quinua, siembra).
parcela(cebada_este,  cebada, crecimiento).

% prevision(Parcela, MinimaPrevista, Nubosidad, Viento).
% (la temperatura minima prevista para la proxima noche)
prevision(papa_norte,   3, despejado, calma).
prevision(haba_sur,     2, parcial,   ligero).
prevision(quinua_alta,  1, despejado, calma).
prevision(cebada_este,  6, nublado,   ligero).

% recomendacion(Riesgo, Accion).
recomendacion(alto,  'Cubrir el cultivo con paja o plastico antes del anochecer').
recomendacion(alto,  'Regar ligeramente por la tarde').
recomendacion(alto,  'Vigilar la parcela durante la madrugada').
recomendacion(medio, 'Tener listo el material para cubrir el cultivo').
recomendacion(medio, 'Revisar la temperatura al atardecer').
recomendacion(bajo,  'No se requiere proteccion; seguir monitoreando').


%% ---------------------------------------------------------------------
%% 2. REGLAS DE RIESGO
%% ---------------------------------------------------------------------
% riesgo_base(Minima, Nubosidad, Viento, Riesgo)
% Las reglas se evaluan en orden. El corte (!) evita que Prolog pruebe
% las demas reglas cuando una ya se cumplio (control de ejecucion).

riesgo_base(Min, _, _, alto)            :- Min =< 0, !.
riesgo_base(Min, despejado, calma, alto) :- Min =< 2, !.
riesgo_base(Min, _, _, medio)           :- Min =< 2, !.
riesgo_base(Min, despejado, calma, medio) :- Min =< 4, !.
riesgo_base(_, _, _, bajo).

% ajustar(RiesgoBase, Etapa, RiesgoFinal)
% En floracion el cultivo es mas sensible: un riesgo medio sube a alto.
ajustar(medio, floracion, alto) :- !.
ajustar(Riesgo, _, Riesgo).

% riesgo(Parcela, Riesgo): une los hechos con las reglas.
riesgo(Parcela, Riesgo) :-
    parcela(Parcela, _, Etapa),
    prevision(Parcela, Min, Nubosidad, Viento),
    riesgo_base(Min, Nubosidad, Viento, Base),
    ajustar(Base, Etapa, Riesgo).

% parcelas con riesgo alto
riesgo_alto(Parcela) :- riesgo(Parcela, alto).


%% ---------------------------------------------------------------------
%% 3. RECOMENDACIONES
%% ---------------------------------------------------------------------
% Una parcela puede tener varias recomendaciones (indeterminismo):
% al pedir mas respuestas con ; Prolog devuelve una por una.

recomendacion_parcela(Parcela, Accion) :-
    riesgo(Parcela, Riesgo),
    recomendacion(Riesgo, Accion).

recomendacion_parcela(Parcela, 'Prioridad: la floracion es la etapa mas sensible al frio') :-
    parcela(Parcela, _, floracion),
    riesgo(Parcela, Riesgo),
    Riesgo \= bajo.


%% ---------------------------------------------------------------------
%% 4. LISTAS
%% ---------------------------------------------------------------------

% lista_parcelas(Lista): las parcelas conocidas.
lista_parcelas([papa_norte, haba_sur, quinua_alta, cebada_este]).

% riesgos_de(ListaParcelas, ListaDePares)
% Recorre una lista con recursion: caso base (lista vacia) y caso general.
riesgos_de([], []).
riesgos_de([Parcela | Resto], [par(Parcela, Riesgo) | RestoPares]) :-
    riesgo(Parcela, Riesgo),
    riesgos_de(Resto, RestoPares).

% reporte(Pares): riesgo de todas las parcelas en una sola consulta.
reporte(Pares) :-
    lista_parcelas(Lista),
    riesgos_de(Lista, Pares).


%% ---------------------------------------------------------------------
%% 5. CONSULTAS DE EJEMPLO (escribelas en la consola de swipl)
%% ---------------------------------------------------------------------
%
%  ?- riesgo(papa_norte, R).            % R = alto
%  ?- riesgo(haba_sur, R).              % R = medio
%  ?- riesgo(cebada_este, R).           % R = bajo
%  ?- riesgo(P, alto).                  % P = papa_norte ; P = quinua_alta
%                                       % (pulsa ; para ver la siguiente)
%  ?- riesgo_alto(P).                   % lo mismo con otro nombre
%  ?- recomendacion_parcela(papa_norte, A).   % varias respuestas con ;
%  ?- reporte(R).                       % lista con el riesgo de todas
%  ?- riesgo_base(1, nublado, ligero, R).     % R = medio
%
