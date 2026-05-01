time(1).
block(a).
place(table).
{ occurs(move(B,To),T) : block(B), place(To) } 0..1 :- time(T).
occurs(move(a,table),1).
#show occurs/2.
