package com.artgallery.app.controller;

import com.artgallery.app.model.*;
import com.artgallery.app.repository.*;
import org.apache.commons.csv.CSVFormat;
import org.apache.commons.csv.CSVPrinter;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.beans.factory.annotation.Autowired;

import javax.servlet.http.HttpServletRequest;
import java.io.*;
import java.util.*;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api")
public class ApiController {

    @Autowired ArtistRepository artistRepo;
    @Autowired PaintingRepository paintingRepo;
    @Autowired ExhibitionRepository exhibitionRepo;
    @Autowired SaleRepository saleRepo;
    @Autowired UserRepository userRepo;
    @Autowired
    private HttpServletRequest httpRequest;

    private String getRoleFromHeader() {
        String username = httpRequest.getHeader("X-USER");
        if (username == null) return null;
        Optional<User> u = userRepo.findByUsername(username);
        return u.map(User::getRole).orElse(null);
    }

    private Optional<User> getUserFromHeader() {
        String username = httpRequest.getHeader("X-USER");
        if (username == null) return Optional.empty();
        return userRepo.findByUsername(username);
    }

    private boolean isAdmin() {
        String role = getRoleFromHeader();
        return "ADMIN".equalsIgnoreCase(role);
    }

    private boolean isOperatorOrAdmin() {
        String role = getRoleFromHeader();
        return "OPERATOR".equalsIgnoreCase(role) || "ADMIN".equalsIgnoreCase(role);
    }

    // READ
    @GetMapping("/artists")
    public List<Artist> listArtists(){ return artistRepo.findAll(); }

    @GetMapping("/paintings")
    public List<Painting> listPaintings(){ return paintingRepo.findAll(); }

    @GetMapping("/exhibitions")
    public List<Exhibition> listExhibitions(){ return exhibitionRepo.findAll(); }

    @GetMapping("/sales")
    public List<Sale> listSales(){ return saleRepo.findAll(); }

    // ADMIN actions
    @PostMapping("/artists")
    public ResponseEntity<?> addArtist(@RequestBody Artist a){
        if (!isAdmin()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Admin only");
        return ResponseEntity.ok(artistRepo.save(a));
    }

    @PostMapping("/paintings")
    public ResponseEntity<?> addPainting(@RequestBody Painting p){
        if (!isAdmin()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Admin only");
        return ResponseEntity.ok(paintingRepo.save(p));
    }

    @PutMapping("/paintings/{id}")
    public ResponseEntity<?> updatePainting(@PathVariable Long id, @RequestBody Painting p){
        if (!isAdmin()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Admin only");
        Optional<Painting> op = paintingRepo.findById(id);
        if (!op.isPresent()) return ResponseEntity.notFound().build();
        Painting cur = op.get();
        cur.setTitle(p.getTitle()); cur.setPrice(p.getPrice()); cur.setYearCreated(p.getYearCreated());
        cur.setArtist(p.getArtist()); cur.setExhibition(p.getExhibition()); cur.setStatus(p.getStatus());
        paintingRepo.save(cur);
        return ResponseEntity.ok(cur);
    }

    @DeleteMapping("/paintings/{id}")
    public ResponseEntity<?> deletePainting(@PathVariable Long id){
        if (!isAdmin()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Admin only");
        paintingRepo.deleteById(id); return ResponseEntity.ok().build();
    }

    @PostMapping("/exhibitions")
    public ResponseEntity<?> addExhibition(@RequestBody Exhibition e){
        if (!isAdmin()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Admin only");
        return ResponseEntity.ok(exhibitionRepo.save(e));
    }

    // Auth
    @PostMapping("/auth")
    public ResponseEntity<String> auth(@RequestBody Map<String,String> body){
        String username = body.get("username"); String password = body.get("password");
        Optional<User> u = userRepo.findByUsername(username);
        if (u.isPresent() && u.get().getPassword().equals(password)) return ResponseEntity.ok(u.get().getRole());
        return ResponseEntity.status(HttpStatus.UNAUTHORIZED).body("Unauthorized");
    }

    // Sell painting (operator/admin)
    @PostMapping("/sell")
    public ResponseEntity<?> sellPainting(@RequestBody Map<String,String> body){
        if (!isOperatorOrAdmin()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Operator or Admin only");
        Long paintingId;
        try { paintingId = Long.parseLong(body.get("paintingId")); } catch (Exception ex) { return ResponseEntity.badRequest().body("Invalid paintingId"); }
        Optional<Painting> op = paintingRepo.findById(paintingId);
        if (!op.isPresent()) return ResponseEntity.status(HttpStatus.NOT_FOUND).body("Painting not found");
        Painting painting = op.get();
        if ("SOLD".equalsIgnoreCase(painting.getStatus())) return ResponseEntity.status(HttpStatus.BAD_REQUEST).body("Painting already sold");
        Optional<User> seller = getUserFromHeader();
        if (!seller.isPresent()) return ResponseEntity.status(HttpStatus.FORBIDDEN).body("Unknown seller");
        // mark painting sold
        painting.setStatus("SOLD");
        paintingRepo.save(painting);
        Sale s = new Sale(null, painting, body.get("customerName"), body.get("saleDate"), painting.getPrice(), seller.get());
        saleRepo.save(s);
        return ResponseEntity.ok(s);
    }

    // Search paintings by artist or title
    @GetMapping("/search/paintings")
    public List<Painting> searchPaintings(@RequestParam Map<String,String> params){
        List<Painting> all = paintingRepo.findAll();
        if (params.containsKey("title")) {
            String title = params.get("title").toLowerCase();
            return all.stream().filter(p -> p.getTitle()!=null && p.getTitle().toLowerCase().contains(title)).collect(Collectors.toList());
        }
        if (params.containsKey("artist")) {
            String a = params.get("artist").toLowerCase();
            return all.stream().filter(p -> p.getArtist()!=null && p.getArtist().getName()!=null && p.getArtist().getName().toLowerCase().contains(a)).collect(Collectors.toList());
        }
        return all;
    }

    // Export sales CSV
    @GetMapping("/export/sales")
    public ResponseEntity<byte[]> exportSalesCsv() throws IOException {
        List<Sale> list = saleRepo.findAll();
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        CSVFormat format = CSVFormat.DEFAULT.withHeader("saleId","paintingTitle","customerName","saleDate","soldPrice","seller");
        try (CSVPrinter printer = new CSVPrinter(new OutputStreamWriter(baos, "UTF-8"), format)) {
            for (Sale s : list) {
                printer.printRecord(s.getSaleId(),
                        s.getPainting()!=null ? s.getPainting().getTitle() : "",
                        s.getCustomerName(), s.getSaleDate(), s.getSoldPrice(),
                        s.getSeller()!=null ? s.getSeller().getUsername() : "");
            }
        }
        byte[] content = baos.toByteArray();
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.parseMediaType("text/csv; charset=UTF-8"));
        headers.setContentDisposition(ContentDisposition.builder("attachment").filename("sales.csv").build());
        return new ResponseEntity<>(content, headers, HttpStatus.OK);
    }
}
