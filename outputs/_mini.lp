block(a;b;c).
place(table).
place(X):-block(X).
stime(1).
time(1).
on(a,b,1).
on(b,table,1).
on(c,table,1).
clear(B,T) :- block(B), not on(_,B,T), stime(T).
occurs(move(a,table),1).
:- occurs(move(B,_),T), not clear(B,T), time(T).
:- occurs(move(_,To),T), block(To), not clear(To,T), time(T).
#show clear/2.
#show occurs/2.
