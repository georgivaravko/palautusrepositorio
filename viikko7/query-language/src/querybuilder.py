from matchers import And, HasAtLeast, PlaysIn, All, Not, HasFewerThan, Or

class QueryBuilder:
    def __init__(self, create_query = All):
        self._create_query = create_query

    def build(self):
        return self._create_query()

    def plays_in(self, team):
        return QueryBuilder(lambda: And(self._create_query(), PlaysIn(team)))

    def has_at_least(self, value, attr):
        return QueryBuilder(lambda: And(self._create_query(), HasAtLeast(value, attr)))

    def has_fewer_than(self, value, attr):
        return QueryBuilder(lambda: And(self._create_query(), HasFewerThan(value, attr)))

    def one_of(self, *queries):
        return QueryBuilder(lambda: And(self._create_query(), Or(*(query.build() for query in queries))))

    def and_query(self, query):
        return QueryBuilder(lambda: And(self._create_query(), query.build()))
