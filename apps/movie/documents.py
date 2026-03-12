from django_elasticsearch_dsl import Document, fields
from django_elasticsearch_dsl.registries import registry
from apps.movie.models import Movie


@registry.register_document
class MovieDocument(Document):
    genres = fields.NestedField(properties={
        "id": fields.KeywordField(),
        "title": fields.KeywordField(),
    })

    class Index:
        name = 'movie'
        settings = {
            'number_of_shards': 1,
            'number_of_replicas': 0,

        }

    class Django:
        model = Movie
        fields = (
            'title',
            'description',
            'poster',
        )
