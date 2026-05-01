#const horizon=2.
time(1..horizon).
stime(1..horizon+1).
block(a;b;c).
place(table).
place(X):-block(X).
on(a,b,1). on(b,table,1). on(c,table,1).
clear(B,T) :- block(B), not on(_,B,T), stime(T).
{ occurs(move(B,To),T) : block(B), place(To) } 0..1 :- time(T).
occurs(move(a,table),1).
:- occurs(move(B,_),T), not clear(B,T), time(T).
:- occurs(move(_,To),T), block(To), not clear(To,T), time(T).
moved(B,T) :- occurs(move(B,_),T), time(T).
on(B,To,T+1) :- occurs(move(B,To),T), time(T).
on(B,P,T+1) :- on(B,P,T), not moved(B,T), time(T).
:- on(B,P1,T), on(B,P2,T), P1!=P2, block(B), place(P1), place(P2), stime(T).
:- block(B), stime(T), not 1 { on(B,P,T) : place(P) }.
:- on(X,B,T), on(Y,B,T), X!=Y, block(B), stime(T).
:- on(B1,B2,T), on(B2,B1,T), block(B1), block(B2), stime(T).
#show occurs/2.
#show on/3.
