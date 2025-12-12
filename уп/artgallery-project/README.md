Art Gallery — учебный Maven Spring Boot проект (demo roles)

По умолчанию в DB создаются пользователи:
 - admin / admin123  (роль ADMIN)
 - seller / sell123  (роль OPERATOR)

Запуск:
1) Установите JDK 11+ и Maven.
2) В папке проекта выполните:
   mvn clean package
   mvn spring-boot:run
3) Откройте UI: http://localhost:8080/
   H2 console: http://localhost:8080/h2-console (JDBC URL: jdbc:h2:file:./data/artgallery-db)
API:
 - GET /api/artists
 - GET /api/paintings
 - GET /api/exhibitions
 - GET /api/sales
 - POST /api/auth  {username,password} -> returns role
 - POST /api/paintings (ADMIN)
 - POST /api/artists (ADMIN)
 - POST /api/exhibitions (ADMIN)
 - POST /api/sell (OPERATOR or ADMIN) with header X-USER set to username
