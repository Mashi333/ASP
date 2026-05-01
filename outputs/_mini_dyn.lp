#const horizon=2.
time(1..horizon).
stime(1..horizon+1).
block(a;b;c).
place(table).
place(X):-block(X).
on(a,b,1). on(b,table,1). on(c,table,1).
clear(B,T) :- block(B), not on(_,B,T), stime(T).
occurs(move(a,table),1).
moved(B,T) :- occurs(move(B,_),T), time(T).
on(B,To,T+1) :- occurs(move(B,To),T), time(T).
on(B,P,T+1) :- on(B,P,T), not moved(B,T), time(T).
#show on/3.
#show moved/2.
