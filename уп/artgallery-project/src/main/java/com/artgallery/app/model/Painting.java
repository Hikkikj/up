package com.artgallery.app.model;
import javax.persistence.*;

@Entity
@Table(name = "paintings")
public class Painting {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long paintingId;
    private String title;
    private Integer yearCreated;
    private Double price;
    @ManyToOne
    private Artist artist;
    @ManyToOne
    private Exhibition exhibition;
    private String status; // AVAILABLE, SOLD, ON_LOAN
    public Painting() {}
    public Painting(Long id, String title, Integer yearCreated, Double price, Artist artist, Exhibition exhibition, String status){
        this.paintingId=id; this.title=title; this.yearCreated=yearCreated; this.price=price; this.artist=artist; this.exhibition=exhibition; this.status=status;
    }
    public Long getPaintingId(){ return paintingId; }
    public String getTitle(){ return title; }
    public Integer getYearCreated(){ return yearCreated; }
    public Double getPrice(){ return price; }
    public Artist getArtist(){ return artist; }
    public Exhibition getExhibition(){ return exhibition; }
    public String getStatus(){ return status; }
    public void setTitle(String t){ this.title=t; }
    public void setYearCreated(Integer y){ this.yearCreated=y; }
    public void setPrice(Double p){ this.price=p; }
    public void setArtist(Artist a){ this.artist=a; }
    public void setExhibition(Exhibition e){ this.exhibition=e; }
    public void setStatus(String s){ this.status=s; }
}
