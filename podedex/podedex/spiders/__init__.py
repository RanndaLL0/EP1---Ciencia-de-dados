from pathlib import Path
import scrapy


class PokeSpider(scrapy.Spider):
    name = "pokespider"
    start_urls = ["https://pokemondb.net/pokedex/all"]

    def parse(self, response):
        linhas = response.css("table#pokedex > tbody > tr")
        for linha in linhas:
            # yield {
            #    "id": linha.css("td:first-child > span::text").get(),
            #    "nome": linha.css("td:nth-child(2) > a::text").get()
            # }
            link = linha.css("td:nth-child(2) > a::attr(href)").get()

            yield response.follow(link, self.parser_pokemon)

    def parser_pokemon(self, response):
        pokemon = {
            "id": "",
            "url": "",
            "nome": "",
            "peso": "",
            "altura": "",
            "tipos": "",
            "habilidades": []
        }

        pokemon['id'] = response.css(
            "table.vitals-table > tbody > tr:nth-child(1) > td > strong::text"
        ).get()
        pokemon['nome'] = response.css("main > h1::text").get()
        pokemon['peso'] = response.css("table.vitals-table > tbody > tr:nth-child(5) > td::text").get()
        pokemon['altura'] = response.css("table.vitals-table > tbody > tr:nth-child(4) > td::text").get()
        pokemon['tipos'] = response.css(
            "table.vitals-table > tbody > tr:nth-child(2) > td > a.type-icon::text"
        ).get()
        pokemon['url'] = response.url

        habilidades_links = response.css("span.text-muted > a::attr(href)").getall()
        for link in habilidades_links:
            yield response.follow(
                link, self.abilities_pages, meta={"pokemon_item": pokemon}
            )

        # yield {
        #     "id": id.get(),
        #     "url": url,
        #     "nome": nome.get(),
        #     "peso": peso.get(),
        #     "altura": altura.get(),
        #     "tipos": tipos.getall(),
        # }

    def abilities_pages(self, response):
        pokemon_item = response.meta['pokemon_item']
        hability_url = response.url
        hability_name = response.css("main.main-content > h1::text").get()
        hability_description = [s.strip() for s in response.xpath("/html/body/main/div[1]/div[1]/p//text()").getall() if s.strip()]
        hability_description = ' '.join(hability_description)
        pokemon_item['habilidades'].append({"habilidade": hability_name ,"url": hability_url, "description": hability_description})

        yield pokemon_item
