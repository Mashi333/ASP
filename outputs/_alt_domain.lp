#const horizon=6.
time(1..horizon).
stime(1..horizon+1).

block(a;b;c).
place(table).
place(B) :- block(B).

clear(B,T) :- block(B), not on(_,B,T), stime(T).

{ occurs(move(B,To),T) : block(B), place(To) } 0..1 :- time(T).

:- occurs(move(B,B),T), time(T).
:- occurs(move(B,_),T), not clear(B,T), time(T).
:- occurs(move(_,To),T), block(To), not clear(To,T), time(T).

moved(B,T) :- occurs(move(B,_),T), time(T).

on(B,To,T+1) :- occurs(move(B,To),T), time(T).
on(B,P,T+1) :- on(B,P,T), time(T), not moved(B,T).

:- on(B,P1,T), on(B,P2,T), P1 != P2, block(B), place(P1), place(P2), stime(T).
:- block(B), stime(T), not 1 { on(B,P,T) : place(P) }.

:- on(X,B,T), on(Y,B,T), X != Y, block(B), stime(T).

above(X,Z,T) :- on(X,Z,T), block(Z), stime(T).
above(X,Z,T) :- on(X,Y,T), above(Y,Z,T), block(Y), block(Z), stime(T).
:- above(B,B,T), block(B), stime(T).

#show occurs/2.
