from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from rest_framework.permissions import AllowAny
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView
from recipe_scrapers import scrape_html

from recipes.api.serializers import JustTheRecipeSerializer
from recipes.http import get as http_get

CACHE_MINUTE = 60
CACHE_HOUR = CACHE_MINUTE * 60
CACHE_HALF_DAY = CACHE_HOUR * 12
CACHE_DAY = CACHE_HALF_DAY * 2

# TODO - rate limit
# https://django-ratelimit.readthedocs.io/en/stable/

class JustTheRecipeView(APIView):
    permission_classes = (AllowAny,)

    @method_decorator(cache_page(CACHE_DAY))
    def get(self, request):
        # validate url exists
        if 'url' not in request.GET:
            raise ValidationError({'url': "Missing 'url' parameter"})
        url = request.GET['url']
        # validate url looks correct
        if not url.startswith('http'):
            raise ValidationError({'url': "Invalid 'url' parameter"})
        # retrieve the recipe webpage HTML
        req = http_get(url, timeout=20)
        if req.status_code < 200 or req.status_code >= 300:
            raise ValidationError({
                'url': 'URL returned an error',
                'status_code': req.status_code,
                'content': req.content,
            })
        html = req.content
        # pass the html alongside the url to our scrape_html function
        try:
            scraper = scrape_html(html, org_url=url, wild_mode=True)
        except Exception:
            raise ValidationError({'url': 'Could not parse recipe from url'})
        # return original format
        if 'original' in request.GET:
            return Response(scraper.to_json())
        # return serialized version
        recipe = JustTheRecipeSerializer(scraper.to_json(), many=False).data
        return Response(recipe)
