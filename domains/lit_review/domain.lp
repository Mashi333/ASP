% Literature review workflow domain
#const maxT=8.
time(0..maxT).
step(1..maxT).

action(generate_keywords; search_papers; filter_papers; summarize_papers; group_themes; draft_review; revise_review).
1 { occurs(A,T) : action(A) } 1 :- step(T), not goal_reached(T-1).

fluent(topic_known).
fluent(keywords_ready).
fluent(papers_found).
fluent(enough_papers).
fluent(papers_filtered).
fluent(summaries_ready).
fluent(themes_ready).
fluent(draft_ready).
fluent(review_revised).

holds(F,T) :- holds(F,T-1), fluent(F), time(T), T > 0, not neg_holds(F,T).

holds(keywords_ready,T)  :- occurs(generate_keywords,T).
holds(papers_found,T)    :- occurs(search_papers,T).
holds(papers_filtered,T) :- occurs(filter_papers,T).
holds(summaries_ready,T) :- occurs(summarize_papers,T).
holds(themes_ready,T)    :- occurs(group_themes,T).
holds(draft_ready,T)     :- occurs(draft_review,T).
holds(review_revised,T)  :- occurs(revise_review,T).
holds(enough_papers,T)   :- occurs(filter_papers,T).

:- occurs(search_papers,T), not holds(keywords_ready,T-1).
:- occurs(filter_papers,T), not holds(papers_found,T-1).
:- occurs(summarize_papers,T), not holds(papers_filtered,T-1).
:- occurs(summarize_papers,T), not holds(enough_papers,T-1).
:- occurs(group_themes,T), not holds(summaries_ready,T-1).
:- occurs(draft_review,T), not holds(themes_ready,T-1).
:- occurs(revise_review,T), not holds(draft_ready,T-1).

goal_reached(T) :- holds(review_revised,T).
#show occurs/2.
