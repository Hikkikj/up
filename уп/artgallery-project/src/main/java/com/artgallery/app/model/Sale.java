package com.artgallery.app.model;
import javax.persistence.*;

@Entity
@Table(name = "sales")
public class Sale {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long saleId;
    @ManyToOne
    private Painting painting;
    private String customerName;
    private String saleDate;
    private Double soldPrice;
    @ManyToOne
    private User seller;
    public Sale() {}
    public Sale(Long id, Painting painting, String customerName, String saleDate, Double soldPrice, User seller){
        this.saleId=id; this.painting=painting; this.customerName=customerName; this.saleDate=saleDate; this.soldPrice=soldPrice; this.seller=seller;
    }
    public Long getSaleId(){ return saleId; }
    public Painting getPainting(){ return painting; }
    public String getCustomerName(){ return customerName; }
    public String getSaleDate(){ return saleDate; }
    public Double getSoldPrice(){ return soldPrice; }
    public User getSeller(){ return seller; }
    public void setPainting(Painting p){ this.painting=p; }
    public void setCustomerName(String c){ this.customerName=c; }
    public void setSaleDate(String d){ this.saleDate=d; }
    public void setSoldPrice(Double p){ this.soldPrice=p; }
    public void setSeller(User u){ this.seller=u; }
}
